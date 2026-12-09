"""Coleta os microdados públicos de vínculos da RAIS (MTE/PDET) de um ano e grava Parquet enxuto.

Lista a pasta do ano no FTP do PDET, baixa todos os arquivos RAIS_VINC_PUB*.7z (um por região),
extrai, lê em blocos (o arquivo de SP passa de 2 GB) e grava
  <saida>/<ano>/<nome_do_arquivo>.parquet
com só as variáveis do estudo. Os brutos são apagados depois de convertidos.

Uso: python scripts/coletar_rais.py --ano 2023 --saida dados_rais
Requer: curl e 7z no PATH; pandas e pyarrow.
"""
import argparse
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

FTP = "ftp://ftp.mtps.gov.br/pdet/microdados/RAIS"

COLUNAS = {
    "cbo2002": ["cboocupacao2002", "cbo2002ocupacao"],
    "idade": ["idade"],
    "sexo": ["sexotrabalhador", "sexo"],
    "escolaridade": ["escolaridadeapos2005"],
    "raca_cor": ["racacor"],
    "vinculo_ativo_3112": ["vinculoativo3112", "indvinculoativo3112"],
    "mes_admissao": ["mesadmissao"],
    "mes_desligamento": ["mesdesligamento"],
    "motivo_desligamento": ["motivodesligamento"],
    "tipo_vinculo": ["tipovinculo"],
    "tipo_admissao": ["tipoadmissao", "tipoadmissaotrabalhador"],
    "tempo_emprego": ["tempoemprego"],
    "horas_contratuais": ["qtdhoracontr"],
    "remun_dezembro_nom": ["vlremundezembronom", "vlremdezembronom"],
    "remun_media_nom": ["vlremunmedianom", "vlremmedianom"],
    "salario_contratual": ["vlsalariocontratual"],
    "tamanho_estab": ["tamanhoestabelecimento"],
    "cnae_subclasse": ["cnae20subclasse"],
    "natureza_juridica": ["naturezajuridica"],
    "municipio": ["municipio"],
    "mun_trab": ["muntrab", "municipiotrab"],
    "ind_simples": ["indsimples", "indestabelecimentoparticipantesimples"],
    "ind_intermitente": ["indtrabintermitente", "indtrabalhointermitente"],
    "ind_parcial": ["indtrabparcial", "indtrabalhoparcial"],
}
NUMERICAS_FLOAT = {"tempo_emprego", "horas_contratuais", "remun_dezembro_nom", "remun_media_nom", "salario_contratual"}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    s = re.sub(r"[^a-z0-9]", "", s.lower())
    return re.sub(r"codigo$", "", s)


def listar(ano):
    r = subprocess.run(["curl", "-sf", "--retry", "5", "--list-only", f"{FTP}/{ano}/"], capture_output=True)
    r.stdout = r.stdout.decode("latin-1")
    nomes = {n.strip() for n in r.stdout.splitlines()}
    # a partir de 2018: arquivos por região (RAIS_VINC_PUB_*); até 2017: um arquivo por UF (AC2015.7z, SP2015.7z...)
    regiao = {n for n in nomes if re.match(r"RAIS_VINC_PUB.*\.(7z|zip)$", n, re.I)}
    uf = {n for n in nomes if re.match(rf"^[A-Z]{{2}}{ano}\.(7z|zip)$", n, re.I)}
    print(f"listagem {ano}: {len(nomes)} nomes; {len(regiao)} por região; {len(uf)} por UF", flush=True)
    return sorted(regiao or uf)


def converter(txt: Path, alvo: Path):
    escritor = None
    total = 0
    with open(txt, encoding="latin-1") as f:
        cab = f.readline()
    sep = ";" if cab.count(";") > cab.count(",") else ","
    for enc in ("latin-1",):
        leitor = pd.read_csv(txt, sep=sep, dtype=str, encoding=enc, chunksize=2_000_000, low_memory=False)
        for bloco in leitor:
            mapa = {norm(c): c for c in bloco.columns}
            out = {}
            if total == 0:
                faltam = [n for n, poss in COLUNAS.items() if not any(x in mapa for x in poss)]
                print(f"  {txt.name}: colunas sem correspondência {faltam}", flush=True)
                if {"cbo2002", "vinculo_ativo_3112", "tipo_vinculo", "tamanho_estab"} & set(faltam):
                    sys.exit(f"{txt.name}: colunas essenciais ausentes; cabeçalho {list(bloco.columns)}")
            for novo, poss in COLUNAS.items():
                col = next((mapa[p] for p in poss if p in mapa), None)
                out[novo] = bloco[col] if col else pd.Series([None] * len(bloco), index=bloco.index, dtype="string")
            df = pd.DataFrame(out)
            df["cbo2002"] = df["cbo2002"].str.replace(r"\D", "", regex=True).str.zfill(6)
            df["cnae_subclasse"] = df["cnae_subclasse"].str.strip().str.zfill(7)
            for c in df.columns:
                if c in NUMERICAS_FLOAT:
                    df[c] = pd.to_numeric(df[c].str.replace(".", "", regex=False).str.replace(",", ".", regex=False), errors="coerce").astype("float32")
                elif c not in ("cbo2002", "cnae_subclasse", "motivo_desligamento"):
                    df[c] = pd.to_numeric(df[c], errors="coerce").astype("Int32")
                else:
                    df[c] = df[c].astype("string")
            tab = pa.Table.from_pandas(df, preserve_index=False)
            if escritor is None:
                escritor = pq.ParquetWriter(alvo, tab.schema, compression="zstd")
            escritor.write_table(tab)
            total += len(df)
    if escritor:
        escritor.close()
    return total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ano", type=int, required=True)
    ap.add_argument("--saida", default="dados_rais")
    a = ap.parse_args()
    arquivos = listar(a.ano)
    if not arquivos:
        print(f"RAIS {a.ano}: nenhum arquivo de vínculos encontrado no FTP"); sys.exit(1)
    dest = Path(a.saida) / str(a.ano)
    dest.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for nome in arquivos:
            alvo = dest / (Path(nome).stem + ".parquet")
            if alvo.exists():
                print(f"{nome}: já existe"); continue
            comp = tmp / nome
            for tent in range(6):
                r = subprocess.run(["curl", "-sfL", "-C", "-", "--retry", "5", "--retry-delay", "30", "-o", str(comp), f"{FTP}/{a.ano}/{nome}"])
                if r.returncode == 0:
                    break
                print(f"{nome}: curl saiu com {r.returncode}; nova tentativa {tent + 1}", flush=True)
                time.sleep(60)
            else:
                sys.exit(f"{nome}: download falhou")
            subprocess.run(["7z", "x", "-y", f"-o{tmp}", str(comp)], check=True, stdout=subprocess.DEVNULL)
            comp.unlink()
            # a partir da RAIS 2023, os arquivos extraídos podem vir sem a extensão .txt ou dentro de subpastas
            extraidos = [p for p in tmp.rglob("*") if p.is_file() and p.suffix.lower() not in (".7z", ".zip")]
            print(f"{nome}: extraídos {[str(p.relative_to(tmp)) + f' ({p.stat().st_size:,} B)' for p in extraidos]}", flush=True)
            if not extraidos:
                sys.exit(f"{nome}: nenhum arquivo extraído")
            for txt in extraidos:
                n = converter(txt, dest / (txt.stem + ".parquet"))
                print(f"{nome} -> {txt.stem}.parquet: {n:,} vínculos".replace(",", "."), flush=True)
                txt.unlink()


if __name__ == "__main__":
    main()
