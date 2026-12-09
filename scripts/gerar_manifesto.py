"""Gera docs/congelamento_v3.json antes da rodada definitiva (protocolo v3.1, seção de versões congeladas).

Registra: commit do código, SHA-256 de cada arquivo de entrada e de cada tabela de correspondência,
limiares dos quintis com precisão integral, regra de fronteira e regras para células ausentes.
"""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from v31_base import R, principal


def sha(p, bloco=1 << 22):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(bloco):
            h.update(b)
    return h.hexdigest()


grupos = {
    "caged_microdados": sorted((R / "dados_caged").glob("caged_*_*.parquet")),
    "rais_microdados": sorted((R / "dados_rais").glob("rais_202[12]_*.parquet")),
    "pnad_microdados": sorted((R / "data/raw/pnad/microdados").glob("PNADC_*.zip")),
    "correspondencias": [R / "data/processed/cbo2002_isco08.csv",
                         R / "data/raw/correspondencias/complementar_cbo2002_isco08.csv",
                         R / "data/raw/correspondencias/correcoes_isco08_sem_nota.csv"]
                        + sorted((R / "data/raw/correspondencias/ocupacoesBR/rda").glob("*.rda"))
                        + [R / "data/raw/correspondencias/bls_isco08_soc10/soc10_isco08.csv"]
                        + sorted((R / "data/raw/correspondencias/onet").glob("*.csv")),
    "exposicao": [R / "data/processed/exposicao_cbo2002.csv", R / "data/processed/exposicao_isco08.csv",
                  R / "data/processed/oit_isco08_2025.csv", R / "data/raw/exposicao/oit/WP140_web.pdf",
                  R / "data/raw/exposicao/eloundou/occ_level.csv"]
                 + sorted((R / "data/raw/exposicao/anthropic").rglob("*.csv")),
    "paineis_derivados": sorted((R / "data/processed/painel").glob("*.parquet")) + [R / "data/processed/pnad_pessoas.parquet"],
    "outros": [R / "data/processed/ipca_mensal.csv"],
}
arquivos = {g: {str(p.relative_to(R)): sha(p) for p in ps if p.exists()} for g, ps in grupos.items()}
q, lim, w, e = principal()
commit = subprocess.run(["git", "-C", str(R), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
man = {
    "protocolo": "docs/metodologia/protocolo_v3_1.pdf",
    "gerado_em_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    "commit_codigo": commit,
    "scripts_da_rodada": ["scripts/v31_base.py", "scripts/rodada_v31.py", "scripts/rodada_v31_extra.py", "scripts/comum.py"],
    "quintis": {
        "medida": "oit_media (ILO WP140, 2025), por CBO 2002",
        "pesos": "vínculos celetistas ativos em 31/12/2021 (RAIS; tipos de vínculo 10,15,20,25,50,55,60,65,70,75,90,95,96,97)",
        "regra": "blocos de nota igual; m = ponto médio acumulado do bloco; quintil = min(floor(5m)+1, 5)",
        "limiares_nota_min_max": {str(k): [repr(v[0]), repr(v[1])] for k, v in lim.items()},
        "participacao_emprego": {str(int(k)): float(v) for k, v in (w.groupby(q).sum() / w[q.notna()].sum()).items()},
        "limiar_fixo_aplicacao": "nota fora dos intervalos vai ao quintil de cima; usado nos cenários de correspondência e na PNAD",
    },
    "regras_celulas": {
        "zeros": "painel balanceado por ocupação (e faixa) nos períodos do modelo; zero = ocupação existente sem admissões",
        "exclusao": "ocupações sem nenhum evento em todos os períodos da faixa saem e são contadas em separacao.csv",
        "taxas": "células com estoque celetista zero em 31/12/2021 ficam fora das taxas e são contadas",
        "suporte_setor": "seções com >= 1000 admissões de Q1 e >= 1000 de Q5 em P0 (todas as idades)",
    },
    "bootstrap": {"replicas": 999, "unidade": "família CBO (4 dígitos)", "semente": 20261208,
                  "mesmo_sorteio_para_beta_e_delta": True},
    "arquivos_sha256": arquivos,
}
(R / "docs/congelamento_v3.json").write_text(json.dumps(man, ensure_ascii=False, indent=1))
print(f"manifesto gravado; commit {commit[:8]}; " + ", ".join(f"{g}: {len(v)}" for g, v in arquivos.items()))
