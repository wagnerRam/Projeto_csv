
from rea_connect.messages import montar_mensagem
import pandas as pd
import os

class ComandosREA:
    def __init__(self, conexao, manager=None):
        self.conexao = conexao
        self.manager = manager
    def enviar_xml(self, xml):
        try:
            self.conexao.socket.sendall(montar_mensagem(xml))
            print("XML enviado ao controlador.")
            return True
        except Exception as e:
            print(f"Erro ao enviar XML: {e}")
            return False

    # ---------------------------------------------------------
    # ENVIA TODOS OS CÓDIGOS VIA ADDLABELCONTENT
    # ---------------------------------------------------------
    def enviar_codigos(self):
        caminho = os.path.join("rea_connect", "codigos", "codigos_gerados.csv")

        if not os.path.exists(caminho):
            print("❌ codigos_gerados.csv não encontrado")
            return

        df = pd.read_csv(caminho, sep=";")

        for codigo in df["CODIGO"]:
            xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<REA-JET>
  <REA-PI version="3.9">
    <Command name="ADDLABELCONTENT" id="200">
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
            ok = self.enviar_xml(xml)
            if ok and self.manager:
                self.manager.enviados.append(codigo)

        print("✔ Todos os códigos enviados ao buffer do REA")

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


    def start(self):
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
        print("✔ Job iniciado")


    def stop(self):
        print("Enviando comando STOPJOB...")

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
        print("✔ Processo de impressão finalizado.")

    # ENCERRAR
    # -------------------------------------------------------------------------
    def sair(self):
        print("🔌 Encerrando conexão com o controlador...")
        self.conexao.desconectar()
        print("Conexão encerrada.")
        exit()