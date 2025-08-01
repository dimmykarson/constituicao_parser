import pytest
from pathlib import Path

# importa o módulo principal (assumindo nome parser.py na raiz do projeto)
from app import parser as p


###############################################################################
# Fixtures de texto curto para testes isolados
###############################################################################

SAMPLE_PREAMB = """Nós, representantes do povo brasileiro, reunidos em..."""

SAMPLE_ARTIGO = """Art. 59. O processo legislativo compreende a elaboração de:\n\nI - emendas à Constituição;\nII - leis complementares;"""

SAMPLE_CAPITULO = """CAPÍTULO I\nDO DIREITO À VIDA\n\nSeção Única\nDas Disposições Gerais\n\nArt. 1º A vida é inviolável.\n§ 1º Esta é uma regra absoluta.\nI - exceção nenhuma.\n"""

###############################################################################
# Testes de utilidades básicas
###############################################################################

def test_roman_to_int():
    assert p._roman_to_int("X") == 10
    assert p._roman_to_int("IV") == 4
    assert p._roman_to_int("XLVII") == 47


###############################################################################
# Testes de extração de caput e artigos
###############################################################################

def test_extract_caput():
    caput = p._extract_caput(SAMPLE_ARTIGO, "Art. 59.")
    assert caput == "O processo legislativo compreende a elaboração de:"


def test_extract_artigos():
    artigos = p._extract_artigos(SAMPLE_ARTIGO)
    assert len(artigos) == 1
    art = artigos[0]
    assert art["numero"] == 59
    assert art["paragrafos"] == []
    assert len(art["incisos"]) == 2
    assert art["incisos"][0]["codigo"]["valor"] == 1  # inciso I

###############################################################################
# Teste de split_chapter + split_section
###############################################################################

def test_split_chapter_section():
    estrutura = p._split_chapter(SAMPLE_CAPITULO)
    # Deve haver 1 seção
    assert estrutura[0]["tipo"] == "CapítuloSemSeção"
  
###############################################################################
# Teste de pipeline completo com arquivo temporário
###############################################################################

@pytest.fixture
def mini_const_file(tmp_path):
    """Cria um arquivo temporário com Preâmbulo + Título I sintetizado."""
    txt = (SAMPLE_PREAMB + "\n\nTÍTULO I\n\n" + SAMPLE_CAPITULO)
    fpath = tmp_path / "mini_cf.txt"
    fpath.write_text(txt, encoding="utf-8")
    return fpath
