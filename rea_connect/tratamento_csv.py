import os
import unicodedata
from pathlib import Path

import pandas as pd
from lxml import etree

BASE_DIR = Path(__file__).resolve().parent
PASTA_CODIGOS = BASE_DIR / "codigos"
PASTA_XML = BASE_DIR / "codigo_xml"
PASTA_CODIGOS.mkdir(parents=True, exist_ok=True)
PASTA_XML.mkdir(parents=True, exist_ok=True)


def remover_acentos(texto: str) -> str:
    normalizado = unicodedata.normalize("NFKD", str(texto))
    return "".join(c for c in normalizado if not unicodedata.combining(c)).upper()


def _ler_csv(caminho: Path) -> pd.DataFrame:
    erros = []
    for encoding in ("utf-8-sig", "cp1252", "latin1"):
        try:
            return pd.read_csv(caminho, encoding=encoding, sep=None, engine="python", dtype=str)
        except UnicodeDecodeError as erro:
            erros.append(str(erro))
    raise ValueError("Não foi possível identificar a codificação do CSV.") from None


def gerar_xml(caminho_csv=None, nome_coluna=None):
    """Lê um CSV, identifica a coluna de códigos e gera o XML de template."""
    arquivo_csv_origem = Path(caminho_csv) if caminho_csv else BASE_DIR / "csv_bruto" / "csv_recebido.csv"
    if not arquivo_csv_origem.is_file():
        raise FileNotFoundError("Arquivo CSV não encontrado.")

    tabela = _ler_csv(arquivo_csv_origem)
    if tabela.empty or len(tabela.columns) == 0:
        raise ValueError("O arquivo CSV está vazio ou não possui cabeçalhos.")

    coluna = None
    if nome_coluna:
        procurada = remover_acentos(nome_coluna.strip())
        coluna = next((c for c in tabela.columns if remover_acentos(c.strip()) == procurada), None)
        if coluna is None:
            raise ValueError(f"A coluna '{nome_coluna}' não foi encontrada no CSV.")
    else:
        coluna = next((c for c in tabela.columns if "CODIGO" in remover_acentos(c)), None)
        if coluna is None:
            raise ValueError("Nenhuma coluna com 'CODIGO' foi encontrada. Informe o nome da coluna.")

    codigos = [str(valor).strip() for valor in tabela[coluna].dropna() if str(valor).strip()]
    if not codigos:
        raise ValueError("A coluna selecionada não contém códigos válidos.")

    raiz = etree.Element("REA-JET")
    reapi = etree.SubElement(raiz, "REA-PI", version="3.9")
    comando = etree.SubElement(reapi, "Command", name="SETLABELCONTENT", id="100")
    data = etree.SubElement(comando, "Data")
    entry = etree.SubElement(data, "Entry")
    referencia = etree.SubElement(entry, "Reference")
    etree.SubElement(referencia, "Job").text = "0"
    etree.SubElement(referencia, "Group").text = "Front"
    etree.SubElement(referencia, "Object").text = "codigo_csv"
    etree.SubElement(referencia, "Content").text = "Texto_1"

    caminho_xml = PASTA_XML / "conteudo_setlabelcontent.xml"
    caminho_xml.write_bytes(etree.tostring(raiz, pretty_print=True, encoding="UTF-8", xml_declaration=True))

    caminho_codigos = PASTA_CODIGOS / "codigos_gerados.csv"
    pd.DataFrame({"CODIGO": codigos}).to_csv(caminho_codigos, sep=";", index=False, encoding="utf-8")

    return str(caminho_xml), codigos


def comparar_codigos():
    caminho_gerados = PASTA_CODIGOS / "codigos_gerados.csv"
    caminho_lidos = PASTA_CODIGOS / "codigos_lidos.csv"
    caminho_saida = PASTA_CODIGOS / "resultado_comparacao.csv"

    if not caminho_gerados.is_file() or not caminho_lidos.is_file():
        raise FileNotFoundError("Arquivos de códigos gerados ou lidos não encontrados.")

    df_gerados = pd.read_csv(caminho_gerados, sep=";", dtype=str).fillna("")
    df_lidos = pd.read_csv(caminho_lidos, sep=";", dtype=str).fillna("")
    if df_lidos.empty or not len(df_lidos.columns):
        raise ValueError("O arquivo de códigos lidos está vazio.")

    coluna_lidos = next((c for c in df_lidos.columns if "CODIGO" in remover_acentos(c)), df_lidos.columns[0])
    conjunto_lidos = set(df_lidos[coluna_lidos].astype(str).str.strip())
    df_gerados["CODIGO LIDO"] = df_gerados["CODIGO"].astype(str).str.strip().apply(
        lambda codigo: "SIM" if codigo in conjunto_lidos else "NÃO"
    )
    df_gerados.to_csv(caminho_saida, sep=";", index=False, encoding="utf-8")
    return str(caminho_saida)


if __name__ == "__main__":
    gerar_xml()
