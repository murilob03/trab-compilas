%{
#include <stdio.h>
#include <stdlib.h>
%}

ID [a-z][a-z0-9_]*
NUM [0-9]+

%%

"program"   {printf("(PROGRAM, %s)\n", yytext);}
"var"       {printf("(VAR, %s)\n", yytext);}
"procedure" {printf("(PROCEDURE, %s)\n", yytext);}
"function"  {printf("(FUNCTION, %s)\n", yytext);}
"begin"     {printf("(BEGIN, %s)\n", yytext);}
"end"       {printf("(END, %s)\n", yytext);}
"if"        {printf("(IF, %s)\n", yytext);}
"then"      {printf("(THEN, %s)\n", yytext);}
"else"      {printf("(ELSE, %s)\n", yytext);}
"while"     {printf("(WHILE, %s)\n", yytext);}
"do"        {printf("(DO, %s)\n", yytext);}
"read"      {printf("(READ, %s)\n", yytext);}
"write"     {printf("(WRITE, %s)\n", yytext);}

"integer"   {printf("(TIPO_INTEIRO, %s)\n", yytext);}
"boolean"   {printf("(TIPO_BOOLEANO, %s)\n", yytext);}
"true"      {printf("(LITERAL_TRUE, %s)\n", yytext);}
"false"     {printf("(LITERAL_FALSE, %s)\n", yytext);}

"+"         {printf("(OP_SOMA, %s)\n", yytext);}
"-"         {printf("(OP_SUBTRACAO, %s)\n", yytext);}
"*"         {printf("(OP_MULTIPLICACAO, %s)\n", yytext);}
"div"       {printf("(OP_DIVISAO, %s)\n", yytext);}

"and"       {printf("(OP_LOGICO_AND, %s)\n", yytext);}
"or"        {printf("(OP_LOGICO_OR, %s)\n", yytext);}
"not"       {printf("(OP_LOGICO_NOT, %s)\n", yytext);}

"="         {printf("(OP_RELACIONAL_IGUAL, %s)\n", yytext);}
"<>"        {printf("(OP_RELACIONAL_DIFERENTE, %s)\n", yytext);}
"<"         {printf("(OP_RELACIONAL_MENOR, %s)\n", yytext);}
">"         {printf("(OP_RELACIONAL_MAIOR, %s)\n", yytext);}
"<="        {printf("(OP_RELACIONAL_MENOR_IGUAL, %s)\n", yytext);}
">="        {printf("(OP_RELACIONAL_MAIOR_IGUAL, %s)\n", yytext);}

":="        {printf("(OP_ATRIBUICAO, %s)\n", yytext);}

":"         {printf("(DOIS_PONTOS, %s)\n", yytext);}
";"         {printf("(PONTO_VIRGULA, %s)\n", yytext);}
"."         {printf("(PONTO_FINAL, %s)\n", yytext);}
","         {printf("(VIRGULA, %s)\n", yytext);}
"("         {printf("(ABRE_PARENTESES, %s)\n", yytext);}
")"         {printf("(FECHA_PARENTESES, %s)\n", yytext);}

{NUM}+{ID}  {printf("Erro léxico: identificador mal formatado: %s", yytext);}
{NUM}   {printf("(NUM, %s)\n", yytext);}
{ID}   {printf("(ID, %s)\n", yytext);}

[ \n\t]+    ;

.   {printf("Erro léxico: símbolo inválido: %s", yytext); /*exit(1);*/}

%%
/* Seção 03: Seção de execução */

int yywrap() {return 1;}