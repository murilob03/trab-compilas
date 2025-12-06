from parser import parser
from semantic import SemanticAnalyzer
import argparse

file_name = argparse.ArgumentParser(
    description="Testa o parser com um arquivo de entrada."
)
file_name.add_argument("input_file", help="Arquivo de entrada para o parser.")
args = file_name.parse_args()

file_name = args.input_file

with open(file_name) as f:
    data = f.read()

ast = parser.parse(data)

if ast is not None:
    print("AST construída com sucesso:")
    print(ast)
else:
    exit(1)
    print("Falha ao construir a AST.")

an = SemanticAnalyzer()
an.analyze(ast)

an.table.dump()

