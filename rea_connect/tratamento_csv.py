import os
import pandas as pd
from lxml import etree
import unicodedata

# === CONFIGURAÇÕES DE PASTAS ===
BASE_DIR = os.path.dirname(__file__)
caminho_codigos = os.path.join(BASE_DIR, 'csv_bruto', 'csv_recebido.csv')
pasta_saida = os.path.join(BASE_DIR, 'codigo_xml')
pasta_codigos = os.path.join(BASE_DIR, 'codigos')

os.makedirs(pasta_saida, exist_ok=True)
os.makedirs(pasta_codigos, exist_ok=True)


def remover_acentos(texto):
    if not isinstance(texto, str):
        return texto
    nfkd = unicodedata.normalize('NFKD', texto)
    return ''.join([c for c in nfkd if not unicodedata.combining(c)]).upper()


def gerar_xml():
    if not os.path.exists(caminho_codigos):
        raise FileNotFoundError(f"Arquivo CSV não encontrado em: {caminho_codigos}")

    tabela_codigos = pd.read_csv(caminho_codigos, encoding="cp1252", sep=';')

    colunas_norm = [remover_acentos(c) for c in tabela_codigos.columns]
    indice_coluna = next((i for i, c in enumerate(colunas_norm) if "CODIGO" in c), None)

    if indice_coluna is None:
        raise ValueError("Nenhuma coluna com 'CODIGO' encontrada no CSV.")

    nome_coluna_original = tabela_codigos.columns[indice_coluna]
    coluna = tabela_codigos[nome_coluna_original]

    # ======================================================
    # XML SETLABELCONTENT (TEMPLATE)
    # ======================================================
    elemento_raiz = etree.Element("REA-JET")
    elemento_reapi = etree.SubElement(elemento_raiz, "REA-PI", version="3.9")
    elemento_comando = etree.SubElement(
        elemento_reapi, "Command", name="SETLABELCONTENT", id="100"
    )
    elemento_data = etree.SubElement(elemento_comando, "Data")
    elemento_entry = etree.SubElement(elemento_data, "Entry")

    elemento_referencia = etree.SubElement(elemento_entry, "Reference")
    etree.SubElement(elemento_referencia, "Job").text = "0"
    etree.SubElement(elemento_referencia, "Group").text = "Front"
    etree.SubElement(elemento_referencia, "Object").text = "codigo_csv"

    # ✅ OBRIGATÓRIO — nome do campo existente no layout
    etree.SubElement(elemento_referencia, "Content").text = "Texto_1"

    # ======================================================
    # LISTA DE CÓDIGOS (USADA PELO ADDLABELCONTENT)
    # ======================================================
    codigos_limpos = []
    for codigo in coluna.dropna():
        codigo_str = str(codigo).strip()
        if codigo_str:
            codigos_limpos.append(codigo_str)

    # ======================================================
    # SALVAR XML DE TEMPLATE
    # ======================================================
    xml_gerado = etree.tostring(
        elemento_raiz,
        pretty_print=True,
        encoding="UTF-8",
        xml_declaration=False
    ).decode()

    arquivo_xml = os.path.join(pasta_saida, "conteudo_setlabelcontent.xml")
    with open(arquivo_xml, "w", encoding="utf-8") as arquivo:
        arquivo.write(xml_gerado)

    # ======================================================
    # SALVAR CSV AUXILIAR DE CÓDIGOS
    # ======================================================
    arquivo_csv = os.path.join(pasta_codigos, "codigos_gerados.csv")
    pd.DataFrame({"CODIGO": codigos_limpos}).to_csv(
        arquivo_csv, sep=';', index=False, encoding="utf-8"
    )

    print(f"✔ XML de template gerado em: {arquivo_xml}")
    print(f"✔ CSV de códigos gerados salvo em: {arquivo_csv}")

    # retorna caminho do XML + lista de códigos
    return arquivo_xml, codigos_limpos


def comparar_codigos():
    caminho_gerados = os.path.join(BASE_DIR, 'codigos', 'codigos_gerados.csv')
    caminho_lidos = os.path.join(BASE_DIR, 'codigos', 'codigos_lidos.csv')
    caminho_saida = os.path.join(BASE_DIR, 'codigos', 'resultado_comparacao.csv')

    if not os.path.exists(caminho_gerados) or not os.path.exists(caminho_lidos):
        print("Arquivos de comparação não encontrados.")
        return

    df_gerados = pd.read_csv(caminho_gerados, sep=';')
    df_lidos = pd.read_csv(caminho_lidos, sep=';')

    nome_coluna_lidos = next(
        (c for c in df_lidos.columns if "CODIGO" in c.upper()),
        df_lidos.columns[0]
    )

    df_gerados["CODIGO LIDO"] = df_gerados["CODIGO"].apply(
        lambda x: "SIM" if x in df_lidos[nome_coluna_lidos].values else "NÃO"
    )

    df_gerados.to_csv(caminho_saida, sep=';', index=False, encoding="utf-8")
    print(f"✔ Relatório de comparação gerado em: {caminho_saida}")


if __name__ == "__main__":
    gerar_xml()
