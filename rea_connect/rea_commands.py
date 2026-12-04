from rea_connect.messages import montar_mensagem


class ComandosREA:
    def __init__(self, conexao, manager=None):
        self.conexao = conexao
        self.manager = manager

    def enviar_xml(self, xml):
        if not self.conexao.conectado or self.conexao.socket is None:
            print("Controlador desconectado; XML não enviado.")
            return False
        try:
            self.conexao.socket.sendall(montar_mensagem(xml))
            print("XML enviado ao controlador.")
            return True
        except OSError as erro:
            print(f"Erro ao enviar XML: {erro}")
            self.conexao.sinalizar_falha(str(erro))
            return False

    def subscribe_event(self, event_name, job_id=0, cmd_id=500):
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="SUBSCRIBE" id="{cmd_id}">
      <Data>
        <EVENT>{event_name}</EVENT>
        <EVENT_ARGS name="JobID" value="{job_id}"/>
      </Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        return self.enviar_xml(xml)

    def enviar_addlabelcontent(self, codigo):
        from xml.etree import ElementTree as ET

        raiz = ET.Element("REA-JET")
        reapi = ET.SubElement(raiz, "REA-PI", version="3.9")
        comando = ET.SubElement(reapi, "Command", name="ADDLABELCONTENT", id="10")
        data = ET.SubElement(comando, "Data")
        entry = ET.SubElement(data, "Entry")
        referencia = ET.SubElement(entry, "Reference")
        ET.SubElement(referencia, "Job").text = "0"
        ET.SubElement(referencia, "Group").text = "Front"
        ET.SubElement(referencia, "Object").text = "codigo_csv"
        ET.SubElement(referencia, "Content").text = "Texto_1"
        ET.SubElement(entry, "Value").text = str(codigo)
        xml = '<?xml version="1.0" encoding="UTF-8"?>\\n' + ET.tostring(raiz, encoding="unicode")
        return self.enviar_xml(xml)

    def start(self):
        setjob = """<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="SETJOB" id="10">
      <Data><Job><Name>codigo_csv</Name></Job></Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        if not self.enviar_xml(setjob):
            return False
        if not self.subscribe_event("PRINTSTART", 0, 501):
            return False
        if not self.subscribe_event("IMAGESTART", 0, 502):
            return False
        startjob = """<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="STARTJOB" id="1">
      <Data><Job id="0"/></Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        enviado = self.enviar_xml(startjob)
        if enviado:
            print("Comando de início enviado.")
        return enviado

    def stop(self):
        stopjob = """<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="STOPJOB" id="2">
      <Data><Job id="0"/></Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        enviado = self.enviar_xml(stopjob)
        if enviado:
            print("Comando de parada enviado.")
        return enviado
