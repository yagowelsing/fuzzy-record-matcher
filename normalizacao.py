import pandas as pd
import unicodedata
import re

# Função responsável por normalizar os dados de entrada, removendo acentos,
# caracteres especiais e convertendo para letras minúsculas.
def normalizar(texto):
    if pd.isna(texto):
        return "99999"

    texto = str(texto).lower()  # CORRIGIDO: era "texto.tolower()" (não existe em Python)
    texto = unicodedata.normalize("NFKD", texto)
    texto = "".join(c for c in texto if not unicodedata.combining(c))

    texto = re.sub(r"[^a-zA-Z0-9\s]", "", texto)
    texto = re.sub(r"\s+", " ", texto).strip()

    return texto