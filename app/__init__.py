"""
Empacotamento do parser da Constituição.
Permite:  from app import parser  ou  import app.parser
"""

from importlib import import_module

# carrega submódulo e o deixa visível como atributo do pacote
parser = import_module(".parser", package=__name__)

__all__ = ["parser"]  
__version__ = "0.1.0"
__author__  = "Dimmy Magalhães"