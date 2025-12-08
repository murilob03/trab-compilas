from parser import parser
from semantic import SemanticAnalyzer
from codegen import CodeGenerator
import argparse
import sys


# args
argp = argparse.ArgumentParser()
argp.add_argument("input_file", help="Arquivo-fonte (.ras)")
argp.add_argument(
    "-d",
    "--dump-symbols",
    action="store_true",
    help="Exibe a tabela de símbolos após o semântico",
)
argp.add_argument(
    "-g", "--mepa", action="store_true", help="Gera código MEPA após o semântico"
)
args = argp.parse_args()

# le arquivo
with open(args.input_file) as f:
    source = f.read()

# constrói AST
ast = parser.parse(source)
if ast is None:
    print("Erro: falha ao construir AST.")
    sys.exit(1)

print("AST construída com sucesso.")

# semântico
sem = SemanticAnalyzer()
sem.analyze(ast)
print("Análise semântica concluída.")
print()

if args.dump_symbols:
    sem.table.dump()

# gera código MEPA
if args.mepa:
    gen = CodeGenerator(sem.table)
    mepa = gen.generate(ast)
    print("\n===== CÓDIGO MEPA =====\n")
    print(mepa)

    out_file = args.input_file + ".mepa"
    with open(out_file, "w") as f:
        f.write(mepa)

    print(f"\nCódigo salvo em {out_file}")
