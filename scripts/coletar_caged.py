"""Coleta os microdados do Novo CAGED (MTE/PDET) e grava uma versão enxuta em Parquet por mês.

Para cada competência AAAAMM baixa, do FTP do PDET, os três arquivos do mês:
  CAGEDMOV (movimentações declaradas no prazo), CAGEDFOR (fora do prazo) e CAGEDEXC (excluídas),
extrai o .7z, padroniza nomes de coluna, mantém só as variáveis do estudo e grava
  <saida>/<tipo>/<AAAAMM>.parquet
Os arquivos brutos são apagados depois de convertidos (cada mês tem centenas de MB).

Uso:
  python scripts/coletar_caged.py --inicio 2020-01 --fim 2026-10 --saida dados_caged
  python scripts/coletar_caged.py --inicio 2026-09 --fim 2026-09   # só um mês, para testar

Requer: curl e 7z (p7zip-full) no PATH; pandas e pyarrow.
"""
import argparse
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

import pandas as pd

FTP = "ftp://ftp.mtps.gov.br/pdet/microdados/NOVO%20CAGED"
TIPOS = ("MOV", "FOR", "EXC")

# nome padronizado -> nomes possíveis no arquivo (sem acento, minúsculo, sem espaço)
COLUNAS = {
    "competencia_mov": ["competenciamov", "competencia"],
    "competencia_dec": ["competenciadec"],
    "competencia_exc": ["competenciaexc"],
    "regiao": ["regiao"],
    "uf": ["uf"],
    "municipio": ["municipio"],
    "secao": ["secao"],
    "subclasse": ["subclasse"],
    "saldo": ["saldomovimentacao"],
    "cbo2002": ["cbo2002ocupacao"],
    "categoria": ["categoria"],
    "grau_instrucao": ["graudeinstrucao"],
    "idade": ["idade"],
    "horas_contratuais": ["horascontratuais"],
    "raca_cor": ["racacor"],
    "sexo": ["sexo"],
    "tipo_empregador": ["tipoempregador"],
    "tipo_estabelecimento": ["tipoestabelecimento"],
    "tipo_movimentacao": ["tipomovimentacao"],
    "ind_intermitente": ["indtrabintermitente"],
    "ind_parcial": ["indtrabparcial"],
    "salario": ["salario"],
    "valor_salario_fixo": ["valorsalariofixo"],
    "unidade_salario": ["unidadesalariocodigo"],
    "tam_estab_jan": ["tamestabjan"],
    "ind_aprendiz": ["indicadoraprendiz"],
    "origem_informacao": ["origemdainformacao"],
    "ind_fora_prazo": ["indicadordeforadoprazo"],
    "ind_exclusao": ["indicadordeexclusao"],
}
INTEIROS = {
    "competencia_mov": "int32", "competencia_dec": "int32", "competencia_exc": "int32",
    "regiao": "int8", "uf": "int8", "municipio": "int32", "saldo": "int8", "categoria": "int16",
    "grau_instrucao": "int8", "idade": "int16", "raca_cor": "int8", "sexo": "int8",
    "tipo_empregador": "int8", "tipo_estabelecimento": "int8", "tipo_movimentacao": "int16",
    "ind_intermitente": "int8", "ind_parcial": "int8", "unidade_salario": "int8",
    "tam_estab_jan": "int8", "ind_aprendiz": "int8", "origem_informacao": "int8",
    "ind_fora_prazo": "int8", "ind_exclusao": "int8",
}


def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", s.lower())


def meses(inicio: str, fim: str):
    a, m = map(int, inicio.split("-"))
    fa, fm = map(int, fim.split("-"))
    while (a, m) <= (fa, fm):
        yield f"{a}{m:02d}"
        m += 1
        if m == 13:
            a, m = a + 1, 1


def baixar(url: str, destino: Path) -> bool:
    r = subprocess.run(["curl", "-sfL", "--retry", "5", "--retry-delay", "20", "--connect-timeout", "60",
                        "-o", str(destino), url])
    return r.returncode == 0 and destino.exists() and destino.stat().st_size > 0


def ler_txt(caminho: Path) -> pd.DataFrame:
    for enc in ("utf-8", "latin-1"):
        try:
            df = pd.read_csv(caminho, sep=";", dtype=str, encoding=enc, low_memory=False)
            break
        except UnicodeDecodeError:
            continue
    mapa = {norm(c): c for c in df.columns}
    out = {}
    for novo, possiveis in COLUNAS.items():
        for p in possiveis:
            if p in mapa:
                out[novo] = df[mapa[p]]
                break
    df = pd.DataFrame(out)
    for c, t in INTEIROS.items():
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce").astype(t.replace("int", "Int"))
    for c in ("salario", "valor_salario_fixo", "horas_contratuais"):
        if c in df:
            df[c] = pd.to_numeric(df[c].str.replace(",", ".", regex=False), errors="coerce").astype("float32")
    for c in ("cbo2002", "subclasse", "secao"):
        if c in df:
            df[c] = df[c].str.strip().astype("string")
    if "cbo2002" in df:
        df["cbo2002"] = df["cbo2002"].str.zfill(6)
    if "subclasse" in df:
        df["subclasse"] = df["subclasse"].str.zfill(7)
    return df


def processar(comp: str, tipo: str, saida: Path, tmp: Path) -> str:
    alvo = saida / tipo.lower() / f"{comp}.parquet"
    if alvo.exists():
        return "já existe"
    ano = comp[:4]
    arq7z = tmp / f"CAGED{tipo}{comp}.7z"
    url = f"{FTP}/{ano}/{comp}/CAGED{tipo}{comp}.7z"
    if not baixar(url, arq7z):
        return "não publicado"
    subprocess.run(["7z", "x", "-y", f"-o{tmp}", str(arq7z)], check=True, stdout=subprocess.DEVNULL)
    txt = next(p for p in tmp.iterdir() if p.suffix.lower() == ".txt" and tipo in p.name.upper())
    df = ler_txt(txt)
    df.insert(0, "arquivo", tipo)
    alvo.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(alvo, index=False, compression="zstd")
    for p in (arq7z, txt):
        p.unlink(missing_ok=True)
    return f"{len(df):,} linhas".replace(",", ".")


def main():
    ap = argparse.ArgumentParser()
    hoje = dt.date.today()
    ap.add_argument("--inicio", default="2020-01")
    ap.add_argument("--fim", default=f"{hoje.year}-{hoje.month:02d}", help="AAAA-MM (padrão: mês atual; meses ainda não publicados são pulados)")
    ap.add_argument("--saida", default="dados_caged")
    ap.add_argument("--tipos", default=",".join(TIPOS))
    a = ap.parse_args()
    fim = a.fim
    saida = Path(a.saida)
    falhas = 0
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        for comp in meses(a.inicio, fim):
            for tipo in a.tipos.split(","):
                try:
                    st = processar(comp, tipo, saida, tmp)
                except Exception as e:  # registra e segue; o resumo final acusa
                    st, falhas = f"ERRO {e}", falhas + 1
                print(f"{comp} {tipo}: {st}", flush=True)
                for p in tmp.iterdir():
                    shutil.rmtree(p) if p.is_dir() else p.unlink()
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
