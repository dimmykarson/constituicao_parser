import re
from pathlib import Path
from typing import List, Dict, Any
import json
import argparse


_ROMAN = {
    'I': 1,  'V': 5,  'X': 10, 'L': 50,
    'C': 100,'D': 500,'M': 1000,
}
def _roman_to_int(s: str) -> int:
    total = 0
    prev = 0
    for ch in reversed(s.upper()):
        val = _ROMAN[ch]
        total += -val if val < prev else val
        prev = val
    return total

# %%
TITLE_RE = re.compile(r"(?im)^\s*T[ÍI]TULO\s+[IVXLCDM]+\b.*$", re.MULTILINE)
CAP_RE = re.compile(r"(?im)^\s*CAP[ÍI]TULO\s+[IVXLCDM]+\b.*$", re.MULTILINE)
ART_RE = re.compile(r"(?im)^\s*(?:Art\.?|Artigo)\s*\d+[º°oª]?\b.*$", re.MULTILINE)
PAR_RE = re.compile(
    r"(?im)^\s*(?:§\s*\d+[º°oª]?|Parágrafo\s+único)\b.*$",  # § 1º …  / Parágrafo único
    re.MULTILINE,
)
INC_RE = re.compile(
    r"(?im)^\s*[IVXLCDM]+\s*[–—-]\s+.*$",                    # I – …  / II - …
    re.MULTILINE,
)
ALI_RE = re.compile(
    r"(?im)^\s*[a-z]\)\s+.*$",    # a) … / b) … / c) …
    re.MULTILINE,
)
SEC_RE = re.compile(
    r"(?im)^\s*Seç[ãa]o\s+[IVXLCDM]+\b.*$",   # Seção I, Seção II …
    re.MULTILINE,
)
SUBSEC_RE = re.compile(
    r"(?im)^\s*Subseç[ãa]o\s+(?:[IVXLCDM]+|Única)\b.*$",   # Subseção I / Subseção Única
    re.MULTILINE,
)
ITEM_RE = re.compile(r"(?im)^\s*\d+\s*[–—-]\s+.*$", re.MULTILINE)


# %%
def _collect_blocks(text: str, pat: re.Pattern[str]) -> list[tuple[int, str]]:
    """Retorna [(offset, cabeçalho), …] dos matches em `text`."""
    return [(m.start(), m.group().strip()) for m in pat.finditer(text)]

# %%
def _extract_subunits(text: str,
                      start_pat: re.Pattern,
                      tipo: str,
                      stop_pat: re.Pattern | None = None
) -> list[dict[str, str]]:
    heads = _collect_blocks(text, start_pat)
    if not heads:
        return []

    bounds = []
    for idx, (ini, cab) in enumerate(heads):
        prox = heads[idx + 1][0] if idx + 1 < len(heads) else len(text)
        if stop_pat:
            stop = stop_pat.search(text, ini)
            if stop:
                prox = min(prox, stop.start())
        bounds.append((ini, prox, cab))

    out = []
    for ini, fim, cab in bounds:          # ← cab = cabeçalho
        out.append({
            "tipo":       tipo,
            "cabecalho":  cab,
            "texto":      text[ini:fim].strip(),   # ← bloco completo!
        })
    return out

# %%
def _rubrica(bloco: str, cabecalho: str) -> str:
    """
    Coleta as linhas logo após `cabecalho` até encontrar
      • linha vazia, ou
      • novo cabeçalho (CAPÍTULO, Seção, Subseção, Artigo).
    """
    start = bloco.find(cabecalho)
    if start == -1:
        return ""
    after = bloco[start + len(cabecalho):]

    rubrica_lines = []
    for ln in after.splitlines():
        clean = ln.strip()

        if not clean and not rubrica_lines:
            continue                    # ignora espaços logo depois do cabeçalho

        # Se detectar **qualquer** outro cabeçalho, para
        if (CAP_RE.match(clean) or SEC_RE.match(clean) or
            SUBSEC_RE.match(clean) or ART_RE.match(clean)):
            break
        if not clean:                   # linha vazia → fim se já começou
            break

        rubrica_lines.append(clean)
    return " ".join(rubrica_lines)


# %%
def _extract_caput(art_txt: str, cabecalho: str) -> str:
    """
    Devolve o caput do artigo: tudo que vem após `cabecalho` até
    encontrar §, inciso ou linha vazia dupla.
    """
    after = art_txt[len(cabecalho):]          # descarta “Art. 32…”
    lines, started = [], False

    for ln in after.splitlines():
        clean = ln.strip()
        if not started and not clean:
            continue                          # pula linhas em branco iniciais
        started = True

        if (PAR_RE.match(clean) or INC_RE.match(clean) or
            not clean):                       # parágrafo, inciso ou 1ª vazia
            break
        lines.append(clean)
    return " ".join(lines).strip()

# %%
def _extract_artigos(bloco: str) -> list[dict[str, Any]]:
    arts = _collect_blocks(bloco, ART_RE)
    arts.append((len(bloco), None))                      # sentinela
    artigos: list[dict[str, Any]] = []

    for (ini, cab), (prox_ini, _) in zip(arts, arts[1:]):
        art_txt = bloco[ini:prox_ini].strip()
        numero  = int(re.search(r"\d+", cab).group())

        # 1) Parágrafos
        paragrafos = _extract_subunits(art_txt, PAR_RE, "Parágrafo")
        for par in paragrafos:
            m = re.search(r"\d+", par["cabecalho"])
            par["codigo"] = int(m.group()) if m else "único"

            # incisos dentro do parágrafo
            incs = _extract_subunits(par["texto"], INC_RE, "Inciso")
            for inc in incs:
                # ——— código do inciso (romano) ———
                rom = re.match(r"\s*([IVXLCDM]+)", inc["cabecalho"], re.I).group(1)
                inc["codigo"] = {
                    "romano": rom.upper(),
                    "valor":  _roman_to_int(rom),
                }
                # alíneas
                alineas = _extract_subunits(inc["texto"], ALI_RE, "Alínea")
                for al in alineas:
                    itens = _extract_subunits(al["texto"], ITEM_RE, "Item")
                    for it in itens:
                        num = int(re.match(r"\s*(\d+)", it["cabecalho"]).group(1))
                        it["codigo"] = num
                    al["itens"] = itens
                    let = re.match(r"\s*([a-z])\)", al["cabecalho"], re.I).group(1)
                    al["codigo"] = let.lower()
                inc["alineas"] = alineas
            par["incisos"] = incs

        # 2) Incisos diretos no artigo
        incisos = _extract_subunits(art_txt, INC_RE, "Inciso", stop_pat=PAR_RE)
        for inc in incisos:
            rom = re.match(r"\s*([IVXLCDM]+)", inc["cabecalho"], re.I).group(1)
            inc["codigo"] = {
                "romano": rom.upper(),
                "valor":  _roman_to_int(rom),
            }
            alineas = _extract_subunits(inc["texto"], ALI_RE, "Alínea")
            for al in alineas:
                itens = _extract_subunits(al["texto"], ITEM_RE, "Item")
                for it in itens:
                    num = int(re.match(r"\s*(\d+)", it["cabecalho"]).group(1))
                    it["codigo"] = num
                al["itens"] = itens
                let = re.match(r"\s*([a-z])\)", al["cabecalho"], re.I).group(1)
                al["codigo"] = let.lower()
            inc["alineas"] = alineas

        artigos.append({
            "tipo":       "Artigo",
            "numero":     numero,
            "cabecalho":  cab,
            "caput":      _extract_caput(art_txt, cab), 
            "rubrica":    "",
            "texto":      art_txt,
            "incisos":    incisos,
            "paragrafos": paragrafos,
        })
    return artigos

# %%
# ────────── 2. Quebra de Seção em Subseções ou Artigos ──────────
def _split_section(sec_txt: str) -> list[dict]:
    """
    Se a seção contiver 'Subseção', devolve:
    [
      {"tipo":"Subseção", "cabecalho":"...", "rubrica":"...", "artigos":[...]},
      ...
    ]
    Caso contrário devolve [{"tipo":"SeçãoSemSubseção","artigos":[...]}]
    """
    subs = _collect_blocks(sec_txt, SUBSEC_RE)

    if subs:                                          # Seção COM subseções
        subs.append((len(sec_txt), None))
        out = []
        for (ini, cab), (prox, _) in zip(subs, subs[1:]):
            blob = sec_txt[ini:prox].strip()
            out.append({
                "tipo":      "Subseção",
                "cabecalho": cab,
                "rubrica":   _rubrica(blob, cab),
                "artigos":   _extract_artigos(blob),
            })
        return out
    else:                                             # Seção SEM subseções
        return [{
            "tipo":    "SeçãoSemSubseção",
            "artigos": _extract_artigos(sec_txt),
        }]

# %%
# ────────── 3. REVISADO _split_chapter ──────────
def _split_chapter(chapter_txt: str) -> list[dict]:
    """
    Divide Capítulo em Seções (e essas em Subseções); se não houver Seção,
    devolve lista única com artigos diretos.
    """
    secoes = _collect_blocks(chapter_txt, SEC_RE)

    if secoes:                                        # Capítulo COM seções
        secoes.append((len(chapter_txt), None))
        out = []
        for (ini, cab), (prox, _) in zip(secoes, secoes[1:]):
            blob = chapter_txt[ini:prox].strip()
            out.append({
                "tipo":      "Seção",
                "cabecalho": cab,
                "rubrica":   _rubrica(blob, cab),
                "conteudo":  _split_section(blob),    # ← chama nova função
            })
        return out
    else:                                             # Capítulo SEM seções
        return [{
            "tipo":    "CapítuloSemSeção",
            "artigos": _extract_artigos(chapter_txt),
        }]


# %%
def split_cf_by_titulos(path_txt: str | Path) -> List[str]:
    """
    Lê o texto integral da Constituição Federal em `path_txt`
    e devolve uma lista em que cada item é o conteúdo de um TÍTULO.
    """
    # 1. Carrega todo o arquivo em memória
    raw = Path(path_txt).read_text(encoding="utf-8")

    # 2. Expressão regular para encontrar blocos de TÍTULO
    # - (?i)      ➜ case-insensitive para "TÍTULO"
    # - (T[ÍI]TULO\s+[IVXLCDM]+.*?) ➜ captura o cabeçalho e o restante
    # - (?=T[ÍI]TULO\s+[IVXLCDM]+\b|$) ➜ pára antes do próximo título ou do fim
    titulo_re = re.compile(
        r"(?i)(T[ÍI]TULO\s+[IVXLCDM]+[\s\S]*?)(?=T[ÍI]TULO\s+[IVXLCDM]+\b|$)",
        re.UNICODE,
    )

    titulos = [m.group(1).strip() for m in titulo_re.finditer(raw)]
    return titulos

# %%
# 3.  Parser de Título ──────────────────────────────────────────────
def parse_title(titulo_txt: str) -> List[Dict[str, Any]]:
    """
    Devolve sequência de blocos na ordem em que aparecem dentro do Título.
    Cada bloco é dict com:
        • tipo        : "Título" | "Capítulo" | "Artigo"
        • cabecalho   : linha do cabeçalho
        • rubrica     : frase após o cabeçalho (se existir; "" caso contrário)
        • texto       : conteúdo integral daquele bloco
    """
    unidades: List[Dict[str, Any]] = []

    # (A) 1º bloco = o próprio TÍTULO --------------------------------
    t_match = TITLE_RE.search(titulo_txt)
    if not t_match:
        raise ValueError("Cabeçalho de TÍTULO não encontrado.")
    t_cab = t_match.group(0).strip()
    t_rub = _rubrica(titulo_txt, t_cab)

    titulo_dict: Dict[str, Any] = {
        "tipo": "Título",
        "cabecalho": t_cab,
        "rubrica": t_rub,
        "capitulos": [],
        "artigos": []
    }


    # 2. Busca capítulos dentro do TÍTULO
    capitulos = _collect_blocks(titulo_txt, CAP_RE)
    if capitulos:                                  # Título com capítulos
        capitulos.append((len(titulo_txt), None))
        for (ini, cab), (prox_ini, _) in zip(capitulos, capitulos[1:]):
            bloco = titulo_txt[ini:prox_ini].strip()
            cap_dict = {
                "tipo":      "Capítulo",
                "cabecalho": cab,
                "rubrica":   _rubrica(bloco, cab),
                # ↓↓↓ agora chama _split_chapter ↓↓↓
                "conteudo":  _split_chapter(bloco),
            }
            titulo_dict["capitulos"].append(cap_dict)
    else:  # título sem capítulos
        titulo_dict["artigos"] = _extract_artigos(titulo_txt)
    return titulo_dict




def parse_constitution(input_path: str | Path,
                       output_path: str | Path) -> None:
    """
    Converte todo o texto da CF‐88 para estrutura JSON e grava em disco.

    Parameters
    ----------
    input_path : str | Path
        Caminho do texto integral da Constituição.
    output_path : str | Path
        Caminho do arquivo .json a ser criado (pastas intermediárias
        serão geradas automaticamente).
    """
    input_path  = Path(input_path)
    output_path = Path(output_path)

    # 1. Carrega e quebra em títulos
    titulos_txt = split_cf_by_titulos(input_path)

    # 2. Analisa cada título
    titulos_parseados = [parse_title(t) for t in titulos_txt]

    # 3. Garante que a pasta de destino exista
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # 4. Salva com formatação legível
    output_path.write_text(
        json.dumps(titulos_parseados, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    print(f"✅ Estrutura salva em {output_path.resolve()}")
