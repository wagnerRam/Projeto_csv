from rea_connect.messages import montar_mensagem
from rea_connect.tratamento_csv import gerar_xml


class ComandosREA:
    def __init__(self, conexao, manager=None):
        self.conexao = conexao          # objeto ConexaoREA
        self.manager = manager          # REAManager (será injetado no main)
    

    # -------------------------------------------------------------------------
    # ENVIO XML PADRÃO
    # -------------------------------------------------------------------------
    def enviar_xml(self, xml):
        """Envia XML sem esperar resposta (REA envia eventos assíncronos)."""
        try:
            self.conexao.socket.sendall(montar_mensagem(xml))
            print("XML enviado ao controlador.")
            return True
        except Exception as e:
            print(f"Erro ao enviar XML: {e}")
            self.conexao.conectado = False
            self.conexao.reconectar()
            return False


    # -------------------------------------------------------------------------
    # STARTJOB
    # -------------------------------------------------------------------------
    def start(self):
        print("Iniciando processo de impressão...")

        setjob = """
<REA-JET>
  <REA-PI version="3.9">
    <Command name="SETJOB" id="10">
      <Data><Job id="0"/></Data>
    </Command>
  </REA-PI>
</REA-JET>"""
        self.enviar_xml(setjob)

        startjob = """
<REA-JET>
  <REA-PI version="3.9">
    <Command name="STARTJOB" id="1">
      <Data><Job id="0"/></Data>
    </Command>
  </REA-PI>
</REA-JET>"""
        self.enviar_xml(startjob)

        print("✔ Impressão iniciada no REA-PI.")


    # -------------------------------------------------------------------------
    # STOPJOB
    # -------------------------------------------------------------------------
    def stop(self):
        print("Enviando comando STOPJOB...")

        stopjob = """
<REA-JET>
  <REA-PI version="3.9">
    <Command name="STOPJOB" id="2">
      <Data><Job id="0"/></Data>
    </Command>
  </REA-PI>
</REA-JET>"""
        self.enviar_xml(stopjob)

        print("✔ Processo de impressão finalizado.")


    # -------------------------------------------------------------------------
    # INFO
    # -------------------------------------------------------------------------
    def info(self):
        info = """
<REA-JET>
  <REA-PI version="3.9">
    <Command name="GETDEVICEINFO" id="5"/>
  </REA-PI>
</REA-JET>"""
        self.enviar_xml(info)


    # -------------------------------------------------------------------------
    # ENVIO DE CSV → GERA XML → ENVIA PARA REA
    # -------------------------------------------------------------------------
    def enviar_csv(self):
        print("Gerando XML do CSV...")
        xml_codigos = gerar_xml()
        self.enviar_xml(xml_codigos)
        print("✔ Códigos enviados ao REA-PI.")


    # -------------------------------------------------------------------------
    # ENCERRAR
    # -------------------------------------------------------------------------
    def sair(self):
        print("🔌 Encerrando conexão com o controlador...")
        self.conexao.desconectar()
        print("Conexão encerrada.")
        exit()
