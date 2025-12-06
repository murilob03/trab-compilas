from parser import parser

with open("testes/sintatico05.ras") as f:
    data = f.read()

ast = parser.parse(data)

if ast is not None:
    print("AST construída com sucesso:")
    print(ast)
else:
    print("Falha ao construir a AST.")