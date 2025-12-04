import socket
import threading
import time
from rea_connect.messages import montar_mensagem

class ConexaoREA:
    def __init__(self, host, porta):
        self.host = host
        self.porta = porta
        self.socket = None
        self.conectado = False

        self.buffer = []
        self._lock = threading.Lock()


    # ------------------------------------------------------------------
    def conectar(self):
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.porta))
            self.conectado = True
            print("✔ Conexão estabelecida com REA-PI")

            msg_inicial = self.socket.recv(1024).decode("utf-8")
            print(f"→ Inicial: {msg_inicial}")

            # selecionar protocolo
            self.socket.sendall(b"\x02REA-PI\x03\n")

            boas_vindas = self.socket.recv(4096).decode("utf-8")
            print(f"→ Welcome: {boas_vindas}")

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

            resp = self.socket.recv(4096).decode("utf-8")
            print(f"→ VersionSelect: {resp}")

        except Exception as e:
            self.conectado = False
            print(f"Erro ao conectar: {e}")


    # ------------------------------------------------------------------
    def iniciar_recebimento(self):
        """Inicia thread que recebe XML assíncrono do REA."""
        t = threading.Thread(target=self._loop_receber, daemon=True)
        t.start()


    # ------------------------------------------------------------------
    def _loop_receber(self):
        """Loop interno que captura mensagens vindas do REA."""
        buffer = b""

        while True:
            try:
                dados = self.socket.recv(4096)
                if not dados:
                    continue

                buffer += dados

                # detectou fim de mensagem
                if b"</REA-JET>" in buffer:
                    partes = buffer.split(b"</REA-JET>")

                    for bloco in partes[:-1]:
                        xml = bloco + b"</REA-JET>"
                        self._armazenar(xml.decode("utf-8"))

                    buffer = partes[-1]

            except Exception as e:
                print("Erro recebendo dados:", e)
                break


    # ------------------------------------------------------------------
    def _armazenar(self, xml):
        """Armazena mensagens recebidas em uma fila segura."""
        with self._lock:
            self.buffer.append(xml)
            #print("XML RECEBIDO:", xml)


    # ------------------------------------------------------------------
    def obter_mensagem(self):
        """Entrega o próximo XML recebido ao REAManager."""
        with self._lock:
            if self.buffer:
                return self.buffer.pop(0)
            return None


    # ------------------------------------------------------------------
    def enviar(self, xml):
        try:
            self.socket.sendall(montar_mensagem(xml))
            return True
        except Exception as e:
            print("Erro ao enviar:", e)
            return False
