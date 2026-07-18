# ==============================================================================
# Verificador de Duplicidade de Produtos
# Adaptado a partir do Verificador FIPE (Yago Welsing Rodrigues Pereira)
#
# Objetivo:
# Identificar possíveis duplicidades de produtos de supermercado
# através de comparação por similaridade de nome.
# ==============================================================================

#BIBLIOTECAS===================================
import pandas as pd
from pathlib import Path
from tkinter import Tk, filedialog
from tkinter import messagebox
from tkinter import simpledialog
import sys

#FUNCOES=======================================
from normalizacao import normalizar
from comparacao import comparar_produto

###=========================================TRATAMENTO=========================================###

#PARAMETROS====================================

root = Tk()
root.withdraw()
root.attributes("-topmost", True)

#LIMITE
LIMITE = simpledialog.askinteger(
    "Limite de Similaridade",
    "Informe o percentual mínimo de similaridade (0 a 100):",
    initialvalue=80,
    minvalue=0,
    maxvalue=100,
    parent=root
)

if LIMITE is None:
    raise SystemExit("Nenhum limite informado.")

#BASE
tabela = filedialog.askopenfilename(
    parent=root,
    title="Selecione a tabela base de produtos",
    filetypes=[("Arquivos CSV", "*.csv")]
)

if not tabela:
    raise SystemExit("Nenhuma tabela base foi selecionada.")

# A tabela gerada usa vírgula como separador e utf-8-sig como encoding.
# Se você trocar para uma exportação real (ex: extração de sistema legado
# em latin1 com ";"), ajuste sep e encoding abaixo.
df = pd.read_csv(tabela, sep=",", encoding="utf-8-sig")

#ENTRADA
arquivo_entrada = filedialog.askopenfilename(
    parent=root,
    title="Selecione a tabela de novos produtos",
    filetypes=[("Arquivos CSV", "*.csv")]
)

if not arquivo_entrada:
    raise SystemExit("Nenhum arquivo de entrada foi selecionado.")

#NORMALIZAÇÃO TABELA ========================
df_normal = df.copy()

for coluna in df_normal.columns:
    df_normal[coluna] = df_normal[coluna].apply(normalizar)

#REMOÇÃO DE FEATURINGS DESNECESSÁRIOS===
# A base de produtos gerada não possui colunas equivalentes a VAR1/VAR2 do
# projeto original. Mantido como no-op seguro (errors="ignore") caso a base
# real venha a ter colunas extras que precisem ser descartadas.
df_normal = df_normal.drop(columns="VAR1", errors="ignore")
df_normal = df_normal.drop(columns="VAR2", errors="ignore")

#REMOÇÃO DE LINHAS DESNECESSÁRIAS=======
# No projeto original havia um filtro por CDTABELA (código da tabela de domínio).
# A base de produtos gerada não tem um campo equivalente, então nenhum filtro
# de linha é aplicado aqui. Se sua base real tiver uma coluna de status/tipo
# (ex: "situacao_produto"), o filtro entraria aqui, no mesmo formato:
# df_normal = df_normal[df_normal["situacao_produto"].astype(str) == "ATIVO"]

###=========================================APLICACAO DA COMPARAÇÃO E PRINT DE SAIDA=========================================###

#PARAMETROS DE ENTRADA======================

entrada = pd.read_csv(arquivo_entrada, sep=",", encoding="utf-8-sig")

#CRIA VERSAO NORMALIZADA (SEM PERDER ORIGINAL)
entrada_normal = entrada.copy()

entrada_normal["nome_produto"] = entrada_normal["nome_produto"].apply(
    lambda x: normalizar(x) if isinstance(x, str) else x
)

entrada_normal["fabricante"] = entrada_normal["fabricante"].apply(
    lambda x: normalizar(x) if isinstance(x, str) else x
)

saida_excel = []

for indice_entrada, linha_entrada in entrada.iterrows():

    #PEGA LINHA NORMALIZADA PARA CALCULO
    linha_normal = entrada_normal.loc[indice_entrada]

    novo_produto = linha_normal.to_dict()

    resultado = comparar_produto(
        novo_produto,
        df_normal,
        df,
        limite=LIMITE
    )

    print("\n==============================================")
    print("PRODUTO DE ENTRADA:")
    print(linha_entrada["nome_produto"])
    print("CODIGO DE BARRAS:")
    print(linha_entrada["codigo_barras"])
    print("==============================================")

    if resultado["duplicado"]:
        print("Possível duplicidade encontrada")
        print("Maior score:", resultado["score"])
        print("Registro encontrado:")
        print(resultado["registro_encontrado"])

        print("\nTabela com registros acima do limite:")
        print(resultado["tabela_scores"])

    else:
        print("Nenhuma duplicidade encontrada dentro do limite")
        print("Maior score:", resultado["score"])

        print("\nTabela com registros acima do limite:")
        print(resultado["tabela_scores"])

    tabela_scores = resultado["tabela_scores"].copy()

    if not tabela_scores.empty:

        for indice_resultado, linha_resultado in tabela_scores.iterrows():

            saida_excel.append({
                "Fabricante Entrada": linha_entrada["fabricante"],
                "Codigo de Barras Entrada": linha_entrada["codigo_barras"],
                "Nome Produto Entrada": linha_entrada["nome_produto"],
                "Score Registro": linha_resultado.get("Score", ""),
                "Nome Produto Encontrado": linha_resultado.get("nome_produto", ""),
                "Melhor Registro Encontrado": resultado["registro_encontrado"]["nome_produto"] if resultado["registro_encontrado"] else "",
                "Codigo Interno Encontrado": linha_resultado.get("codigo_interno", ""),
                "Limite Utilizado": LIMITE,
                "Score Máximo Grupo": resultado["score"],
            })

    else:

        saida_excel.append({
            "Fabricante Entrada": linha_entrada["fabricante"],
            "Codigo de Barras Entrada": linha_entrada["codigo_barras"],
            "Nome Produto Entrada": linha_entrada["nome_produto"],
            "Score Registro": "",
            "Nome Produto Encontrado": "Nenhum registro encontrado acima do limite",
            "Melhor Registro Encontrado": "",
            "Codigo Interno Encontrado": "",
            "Limite Utilizado": LIMITE,
            "Score Máximo Grupo": resultado["score"],
        })

#SELEÇÃO DA PASTA DE SAÍDA
if getattr(sys, 'frozen', False):
    pasta_base = Path(sys.executable).parent
else:
    pasta_base = Path(__file__).parent

pasta_saida = pasta_base / "Verificacao_Produtos_Duplicados"
pasta_saida.mkdir(exist_ok=True)

nome_tabela_entrada = Path(arquivo_entrada).stem

arquivo_saida = pasta_saida / f"{nome_tabela_entrada}_saida_comparacao.xlsx"

df_saida_excel = pd.DataFrame(saida_excel)

df_saida_excel.to_excel(
    arquivo_saida,
    index=False,
    engine="openpyxl"
)

messagebox.showinfo(
    "Concluído",
    f"Arquivo gerado com sucesso:\n{arquivo_saida}"
)