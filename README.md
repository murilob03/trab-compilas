# **README**

Este script executa o compilador Rascal/MiniPascal:

* constrói a **AST**
* realiza a **análise semântica**
* opcionalmente exibe a **tabela de símbolos**
* opcionalmente gera **código MEPA**

---

## **Uso básico**

```
python3 main.py arquivo.ras
```

Executa parser + semântico.

---

## **Opções**

### **`-d` / `--dump-symbols`**

Mostra a tabela de símbolos após o semântico.

```
python3 main.py arquivo.ras -d
```

---

### **`-g` / `--mepa`**

Gera código MEPA a partir da AST.

```
python3 main.py arquivo.ras -g
```

O código é impresso no terminal e salvo em:

```
arquivo.ras.mepa
```

---

## **Exemplos**

Mostrar tabela de símbolos + gerar MEPA:

```
python3 main.py exemplo.ras -d -g
```

Só gerar MEPA:

```
python3 main.py exemplo.ras -g
```

Só análise semântica:

```
python3 main.py exemplo.ras
```