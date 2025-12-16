from rea_connect.messages import montar_mensagem


class ComandosREA:
    def __init__(self, conexao, manager=None):
        self.conexao = conexao
        self.manager = manager

    # ---------------------------------------------------------
    def enviar_xml(self, xml):
        try:
            self.conexao.socket.sendall(montar_mensagem(xml))
            print("XML enviado ao controlador.")
            return True
        except Exception as e:
            print(f"Erro ao enviar XML: {e}")
            return False

    # ---------------------------------------------------------
    # SUBSCRIBE DE EVENTOS (REA-PI 3.9)
    # ---------------------------------------------------------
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
        self.enviar_xml(xml)

    # ---------------------------------------------------------
    def enviar_addlabelcontent(self, codigo):
        xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="ADDLABELCONTENT" id="10">
      <Data>
        <Entry>
          <Reference>
            <Job>0</Job>
            <Group>Front</Group>
            <Object>codigo_csv</Object>
            <Content>Texto_1</Content>
          </Reference>
          <Value>{codigo}</Value>
        </Entry>
      </Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        self.enviar_xml(xml)

    # ---------------------------------------------------------
    # START CORRETO COM SUBSCRIBE
    # ---------------------------------------------------------
    def start(self):
        # SETJOB
        setjob = """<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="SETJOB" id="10">
      <Data>
        <Job>
          <Name>codigo_csv</Name>
        </Job>
      </Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        self.enviar_xml(setjob)

        # 🔔 SUBSCRIÇÕES (ESSENCIAL)
        self.subscribe_event("PRINTSTART", 0, 501)
        self.subscribe_event("IMAGESTART", 0, 502)

        # STARTJOB
        startjob = """<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="STARTJOB" id="1">
      <Data>
        <Job id="0"/>
      </Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        self.enviar_xml(startjob)
        print("✔ Job iniciado com eventos subscritos")

    # ---------------------------------------------------------
    def stop(self):
        stopjob = """<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="STOPJOB" id="2">
      <Data>
        <Job id="0"/>
      </Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        self.enviar_xml(stopjob)
        print("✔ Job finalizado")
