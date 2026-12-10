"""Gera zenodo/iatb.json, o índice lido pelo userscript de envio ao Zenodo.

Para cada artigo da série (artigo/<CODIGO>_<lang>.tex e .pdf), extrai título,
resumo, palavras-chave e referências do .tex, calcula o SHA-256 de cada PDF e
fixa as URLs dos PDFs no commit atual (raw.githubusercontent.com/<repo>/<sha>/...).
Os PDFs precisam estar commitados e sem alterações locais: o script confere.

Uso: python zenodo/gerar_indice.py   (depois: git add zenodo/iatb.json && commit && push)
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
REPO = "willianwistuba/ia-trabalho-br"
LANGS = ["pt", "en", "es", "de", "fr"]
ISO3 = {"pt": "por", "en": "eng", "es": "spa", "de": "deu", "fr": "fra"}
ARTIGOS = [  # um item por artigo da série; parte define o vínculo "continues"
    {"code": "IATB-01", "slug": "exposicao-ia-emprego-brasil", "part": 1, "date": "2026-12-10",  # code: nome interno dos arquivos em artigo/
     "extras": [  # anexos além dos PDFs do artigo: (caminho no repositório, nome no Zenodo)
         ("docs/metodologia/protocolo_v3_11.pdf", "exposicao-ia-emprego-brasil_protocolo_v3.11_PT.pdf"),
         ("docs/apendice_resultados_v31.pdf", "exposicao-ia-emprego-brasil_material_suplementar_PT.pdf"),
     ]},
]


def git(*a):
    return subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()


def chaves(s, i):
    """Devolve (conteúdo, fim) do grupo {...} que começa em s[i] == '{'."""
    n = 0
    for j in range(i, len(s)):
        if s[j] == "{": n += 1
        elif s[j] == "}":
            n -= 1
            if n == 0: return s[i + 1:j], j + 1
    raise ValueError("chaves desbalanceadas")


def texto(t):
    """LaTeX simples -> texto puro."""
    t = re.sub(r"\\href\{([^}]*)\}\{\\nolinkurl\{[^}]*\}\}", r"\1", t)
    t = re.sub(r"\\href\{([^}]*)\}\{([^}]*)\}", r"\2 (\1)", t)
    t = re.sub(r"\\(?:url|nolinkurl)\{([^}]*)\}", r"\1", t)
    for _ in range(3):
        t = re.sub(r"\\(?:emph|textbf|textit|mathrm|text)\{([^{}]*)\}", r"\1", t)
    t = t.replace("\\\\", " ")
    rep = {r"\%": "%", "{,}": ",", r"\&": "&", r"\_": "_", r"\#": "#", r"\$": "$",
           "---": "-", "--": "–", r"\,": " ", "~": " ", r"\textperiodcentered{}": "·",
           "``": '"', "''": '"', r"\ldots": "…"}
    for a, b in rep.items():
        t = t.replace(a, b)
    t = re.sub(r"\\[a-zA-Z]+\*?", "", t).replace("{", "").replace("}", "").replace("$", "")
    return re.sub(r"\s+", " ", t).strip()


def ler_tex(p):
    s = p.read_text(encoding="utf-8")
    i = s.index(r"\title{") + len(r"\title")
    titulo, _ = chaves(s, i)
    abs_ = s[s.index(r"\begin{abstract}") + 16: s.index(r"\end{abstract}")]
    resumo = abs_.split(r"\\[4pt]")[0]
    kw_linha = re.search(r"\\textbf\{[^}]*\}\s*(.*?)\.\s*(?:\\\\|$)", abs_.split(r"\\[4pt]")[1], re.S).group(1)
    refs = re.findall(r"\\bibitem\{[^}]*\}\s*(.*?)(?=\\bibitem|\\end\{thebibliography\})", s, re.S)
    return {
        "title": texto(titulo),
        "abstract": texto(resumo),
        "keywords": [texto(k) for k in kw_linha.split(";") if k.strip()],
        "references": [texto(r) for r in refs],
    }


def main():
    sha = git("rev-parse", "HEAD")
    notas = []
    for art in ARTIGOS:
        code, langs, faltam = art["code"], {}, []
        for l in LANGS:
            tex, pdf = RAIZ / f"artigo/{code}_{l}.tex", RAIZ / f"artigo/{code}_{l}.pdf"
            if not (tex.exists() and pdf.exists()):
                faltam.append(l); continue
            rel = pdf.relative_to(RAIZ).as_posix()
            if git("status", "--porcelain", "--", rel) or not git("ls-files", "--", rel):
                sys.exit(f"{rel} não está commitado ou tem alterações locais: faça commit antes de gerar o índice.")
            d = ler_tex(tex)
            d.update(iso=ISO3[l], pdf=f"https://raw.githubusercontent.com/{REPO}/{sha}/{rel}",
                     sha256=hashlib.sha256(pdf.read_bytes()).hexdigest(), bytes=pdf.stat().st_size)
            langs[l] = d
        extras = []
        for rel, key in art.get("extras", []):
            f = RAIZ / rel
            if git("status", "--porcelain", "--", rel) or not git("ls-files", "--", rel):
                sys.exit(f"{rel} não está commitado ou tem alterações locais: faça commit antes de gerar o índice.")
            extras.append({"key": key, "url": f"https://raw.githubusercontent.com/{REPO}/{sha}/{rel}",
                           "sha256": hashlib.sha256(f.read_bytes()).hexdigest(), "bytes": f.stat().st_size})
        notas.append({
            "code": code, "slug": art.get("slug", code), "part": art["part"], "date": art.get("date"), "extras": extras,
            "pronto": not faltam, "faltam": faltam, "langs": langs,
            "references": langs.get("pt", next(iter(langs.values())))["references"] if langs else [],
            "related": [
                {"identifier": f"https://github.com/{REPO}", "relation": "issupplementedby", "type": "software"},
                {"identifier": f"https://github.com/{REPO}/tree/{sha}", "relation": "issupplementedby", "type": "software"},
            ],
        })
    saida = {"repo": f"https://github.com/{REPO}",
             "commit": sha, "langs_order": LANGS, "notes": notas}
    (RAIZ / "zenodo/iatb.json").write_text(json.dumps(saida, ensure_ascii=False, indent=1), encoding="utf-8")
    for n in notas:
        print(n["code"], "pronto" if n["pronto"] else f"faltam {n['faltam']}", "| commit", sha[:7])


if __name__ == "__main__":
    main()
