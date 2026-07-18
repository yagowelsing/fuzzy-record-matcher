import pandas as pd
from rapidfuzz import fuzz
from normalizacao import normalizar

# COLUNA_ENTRADA: coluna da tabela de entrada que traz o nome do produto novo
# COLUNA_BASE: coluna da tabela base que traz o nome do produto já cadastrado
COLUNA_ENTRADA = "nome_produto"
COLUNA_BASE = "nome_produto"

def comparar_produto(novo_produto, df_base, df_original, limite):
    novo_normal = {}

    for campo, valor in novo_produto.items():
        novo_normal[campo] = normalizar(valor)

    melhor_score = 0
    melhor_registro = None
    melhor_indice = None
    registros_acima_limite = []

    for indice, linha in df_base.iterrows():

        """
        #CASO A DATA DE INICIO DE VIGENCIA SEJA DIFERENTE, JA ZERA E PASSA
        #O OBJETIVO É IGNORAR O QUE TIVER POSSIBILIDADE DE ESTAR FORA DAS POSSIBILIDADES DE DUPLICATA
        if novo_normal["data_inicio_vigencia"] != linha["data_inicio_vigencia"]:
            continue
        """

        ### AQUI SERIA APLICADA UMA LIMITAÇÃO PARA CONSIDERAR SOMENTE DATAS POSTERIORES A UM ANO DE CORTE.
        ### DESATIVADA PARA RODAR TESTES (a base gerada tem produtos de 2018 a 2024,
        ### então um filtro "ano > 2025" excluiria tudo)
        #
        # ano_linha = int(linha["data_inicio_vigencia"][:4])
        # if ano_linha <= 2025:
        #     continue

        score_nome = fuzz.token_set_ratio(
            novo_normal[COLUNA_ENTRADA],
            linha[COLUNA_BASE]
        )

        score_final = score_nome

        if score_final > 100:
            score_final = 100

        if score_final >= limite:
            registro = linha.to_dict()
            registro[COLUNA_BASE] = df_original.loc[indice, COLUNA_BASE]
            registro["Score"] = score_final
            registros_acima_limite.append(registro)

        if score_final > melhor_score:
            melhor_score = score_final
            melhor_registro = linha
            melhor_indice = indice

    tabela_scores = pd.DataFrame(registros_acima_limite)

    if melhor_score >= limite:
        registro_encontrado = melhor_registro.to_dict()
        registro_encontrado[COLUNA_BASE] = df_original.loc[melhor_indice, COLUNA_BASE]

        return {
            "duplicado": True,
            "score": melhor_score,
            "registro_encontrado": registro_encontrado,
            "tabela_scores": tabela_scores
        }

    return {
        "duplicado": False,
        "score": melhor_score,
        "registro_encontrado": None,
        "tabela_scores": tabela_scores
    }