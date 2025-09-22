import os
import pandas as pd
from lxml import etree


caminho_csv = os.path.join(os.path.dirname(__file__), 'csv', 'teste_leitura_csv.CSV')

def gerar_xml():
    tabela_codigos = pd.read_csv(caminho_csv, encoding="cp1252", sep=';')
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

    for codigo in coluna:
        codigo_str = str(codigo).strip()
        if codigo_str:
            etree.SubElement(elemento_entry, "Value").text = codigo_str

    xml_gerado = etree.tostring(
        elemento_raiz,
        pretty_print=True,
        encoding="UTF-8",
        xml_declaration=False
    ).decode()

    arquivo_xml = os.path.join(os.path.dirname(__file__), "csv/codigo_xml/conteudo_setlabelcontent.xml")
    with open(arquivo_xml, "w", encoding="utf-8") as arquivo:
        arquivo.write(xml_gerado)

    return xml_gerado

if __name__ == '__main__':
    gerar_xml()











