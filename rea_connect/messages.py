def montar_mensagem(xml):
    transforma_xml_bytes = xml.encode("utf-8")
    header = f"Content-Length: {len(transforma_xml_bytes)}\n\n"
    print(f"Enviando {len(transforma_xml_bytes)} bytes")
    return header.encode("utf-8") + transforma_xml_bytes