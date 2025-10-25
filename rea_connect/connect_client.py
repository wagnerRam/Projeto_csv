import socket
import time
from rea_connect.messages import montar_mensagem


class ConexaoREA:
    def __init__(self, host, porta):
        self.host = host
        self.porta = porta
        self.socket = None
        self.conectado = False
    
    def conectar(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.porta))
            self.conectado = True
            print("Conexão estabelecida")

            msg_inicial = self.socket.recv(1024).decode("utf-8")
            print(f"Primeira mensagem do controlador: {msg_inicial}")

            self.socket.sendall(b"\x02REA-PI\x03\n")
            print("Protocolo REA-PI selecionado")

            welcome = self.socket.recv(4096).decode("utf-8")
            print(f"welcome: {welcome}")

            versao = """
            <REA-JET>
            <REA-PI>
                <VersionSelect>
                <Version>3.9</Version>
                </VersionSelect>
            </REA-PI>
            </REA-JET>
            """
            self.socket.sendall(montar_mensagem(versao)) 
            resposta = self.socket.recv(4096).decode("utf-8")
            print(f"VersionSelection: {resposta}")

        except Exception as e:
            self.conectado = False
            print(f"Erro ao conectar: {e}")

    def reconectar(self):
        while not self.conectado:
            print("Tentando reconectar ao controlador...")
            try:
                self.conectar()
            except Exception as e:
                print(f"Erro na tentativa de reconexão: {e}")

            if not self.conectado:
                print("Falha na conexão. Tentando novamente em 5 segundos...")
                time.sleep(5)
                
    def verificar_conexao(self):
        try:
            self.socket.send(b'')
            return True
        except Exception:
            self.conectado = False
            print("Conexão perdida. Tentando reconectar...")
            self.reconectar()
            return False

    def enviar(self, mensagem):
        if not self.verificar_conexao():
            return False
        try:
            self.socket.sendall(montar_mensagem(mensagem))
            print("Mensagem enviada ao controlador.")
            return True
        except Exception as e:
            print(f"Erro ao enviar mensagem: {e}")
            self.conectado = False
            self.reconectar()
            return False
        
    def desconectar(self):
        if self.socket:
            try:
                self.socket.close()
                print("Conexão encerrada com o controlador.")
            except Exception as e:
                print(f"Erro ao desconectar: {e}")
        self.conectado = False
