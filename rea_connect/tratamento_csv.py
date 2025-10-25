import os
import pandas as pd
from lxml import etree


BASE_DIR = os.path.dirname(__file__)
caminho_csv = os.path.join(BASE_DIR, 'csv', 'teste_leitura_csv.CSV')

def gerar_xml():

    if not os.path.exists(caminho_csv):
        raise FileNotFoundError(f"Arquivo CSV não encontrado em: {caminho_csv}")

    tabela_codigos = pd.read_csv(caminho_csv, encoding="cp1252", sep=';')
    
    if 'CÓDIGO INTERNO' not in tabela_codigos.columns:
        raise ValueError("Coluna 'CÓDIGO INTERNO' não encontrada no CSV")

    coluna = tabela_codigos['CÓDIGO INTERNO']

    elemento_raiz = etree.Element("REA-JET")
    elemento_reapi = etree.SubElement(elemento_raiz, "REA-PI", version="3.9")
    elemento_comando = etree.SubElement(elemento_reapi, "Command", name="SETLABELCONTENT", id="100")
    elemento_data = etree.SubElement(elemento_comando, "Data")
    elemento_entry = etree.SubElement(elemento_data, "Entry")

    elemento_referencia = etree.SubElement(elemento_entry, "Reference")
    etree.SubElement(elemento_referencia, "Job").text = "0"
    etree.SubElement(elemento_referencia, "Group").text = "1"
    etree.SubElement(elemento_referencia, "Object").text = "codigo_csv"
    etree.SubElement(elemento_referencia, "Content").text = "Texto_1"


    for codigo in coluna.dropna():
        codigo_str = str(codigo).strip()
        if codigo_str:
            etree.SubElement(elemento_entry, "Value").text = codigo_str


    xml_gerado = etree.tostring(
        elemento_raiz,
        pretty_print=True,
        encoding="UTF-8",
        xml_declaration=False
    ).decode()


    pasta_saida = os.path.join(BASE_DIR, "csv", "codigo_xml")
    os.makedirs(pasta_saida, exist_ok=True)
    arquivo_xml = os.path.join(pasta_saida, "conteudo_setlabelcontent.xml")

    with open(arquivo_xml, "w", encoding="utf-8") as arquivo:
        arquivo.write(xml_gerado)

    print(f"XML gerado e salvo em: {arquivo_xml}")
    return xml_gerado

if __name__ == '__main__':
    gerar_xml()
