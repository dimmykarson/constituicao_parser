# -*- coding: utf-8 -*-
"""
Salva a Constituição Federal estruturada em um único JSON.

Uso rápido
----------
python cf2json.py \
    --fonte dataset/cnf_compilada_ago_2025.txt \
    --saida resultado/estrutura_cf.json
"""
from pathlib import Path
import argparse
import json

from parser import parse_constitution

# ----------------------------------------------------------------------
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Converte a Constituição Federal em JSON estruturado."
    )
    parser.add_argument(
        "-f", "--fonte", required=True,
        help="Arquivo .txt com a Constituição compilada."
    )
    parser.add_argument(
        "-s", "--saida", required=True,
        help="Caminho do .json de saída."
    )
    args = parser.parse_args()
    parse_constitution(args.fonte, args.saida)
