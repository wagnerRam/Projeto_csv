from rea_connect.messages import montar_mensagem
from rea_connect.tratamento_csv import gerar_xml

class ComandosREA:
    def __init__(self, conexao):
        self.conexao = conexao  # recebe o objeto ConexaoREA

    def enviar_xml(self, xml):
        try:
            self.conexao.socket.sendall(montar_mensagem(xml))
            resposta = self.conexao.socket.recv(8192).decode("utf-8")
            print(f"Resposta: {resposta}")
            return resposta
        except Exception as e:
            print(f"Erro ao enviar XML: {e}")
            self.conexao.conectado = False
            self.conexao.reconectar()
            return None

    def start(self):
        setjob = """<REA-JET>
        <REA-PI version="3.9">
        <Command name="SETJOB" id="10">
        <Data><Job id="0"/></Data>
        </Command>
        </REA-PI>
        </REA-JET>"""
        self.enviar_xml(setjob)

        startjob = """<REA-JET>
        <REA-PI version="3.9">
        <Command name="STARTJOB" id="1">
        <Data><Job id="0"/></Data>
        </Command>
        </REA-PI>
        </REA-JET>"""
        self.enviar_xml(startjob)

    def stop(self):
        stopjob = """<REA-JET>
        <REA-PI version="3.9">
        <Command name="STOPJOB" id="2">
        <Data><Job id="0"/></Data>
        </Command>
        </REA-PI>
        </REA-JET>"""
        self.enviar_xml(stopjob)

    def info(self):
        info = """<REA-JET>
        <REA-PI version="3.9">
        <Command name="GETDEVICEINFO" id="5"/>
        </REA-PI>
        </REA-JET>"""
        self.enviar_xml(info)

    def enviar_csv(self):
        xml_codigos = gerar_xml()
        self.enviar_xml(xml_codigos)

    def sair(self):
        self.conexao.desconectar()
        print("Conexão encerrada.")
        exit()
