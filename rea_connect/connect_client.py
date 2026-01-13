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

    # --------------------------------------------------------------
    
    def conectar(self):
        try:
            if self.socket:
                self.desconectar()

            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.porta))
            self.conectado = True
            print("✔ Conexão estabelecida com REA-PI")

            # Handshake inicial
            msg_inicial = self.socket.recv(1024).decode("utf-8")
            print(f"→ Inicial: {msg_inicial}")

            self.socket.sendall(b"\x02REA-PI\x03\n")

            boas_vindas = self.socket.recv(4096).decode("utf-8")
            print(f"→ Welcome: {boas_vindas}")

            # VersionSelect
            versao = """<?xml version="1.0" encoding="UTF-8"?>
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
            print(f"→ VersionSelect: {resposta}")

        except Exception as e:
            self.conectado = False
            print("Erro ao conectar:", e)
    
    # --------------------------------------------------------------
    
    def desconectar(self):
        try:
            if self.socket:
                try:
                    self.socket.shutdown(socket.SHUT_RDWR)
                except:
                    pass
                self.socket.close()
        except:
            pass
        self.socket = None
        self.conectado = False
        print("Socket desconectado.")


    # --------------------------------------------------------------
    
    def iniciar_recebimento(self):
        t = threading.Thread(target=self._loop_receber, daemon=True)
        t.start()

    # --------------------------------------------------------------
    
    def sinalizar_falha(self, motivo="falha desconhecida"):
        """
        Central de tratamento de falhas de comunicação.
        """

        # Proteção contra múltiplas chamadas
        if not self.conectado:
            return

        print(f"[FALHA DE CONEXÃO] {motivo}")

        # Atualiza estado
        self.conectado = False

        # Fecha socket
        try:
            if self.socket:
                try:
                    self.socket.shutdown(socket.SHUT_RDWR)
                except Exception:
                    pass
                self.socket.close()
        except Exception:
            pass
        finally:
            self.socket = None

        #reconexão automática em thread separada
        threading.Thread(
            target=self._loop_reconectar,
            daemon=True
        ).start()

    # --------------------------------------------------------------
    
    def _loop_reconectar(self):
        """
        Thread responsável por tentar reconectar com backoff progressivo.
        """
        tentativas = 0
        atrasos = [1, 3, 5, 10]  # segundos

        print("🔄 Iniciando rotina de reconexão automática...")

        while not self.conectado:
            atraso = atrasos[min(tentativas, len(atrasos) - 1)]
            print(f"🔄 Tentativa de reconexão em {atraso}s...")
            time.sleep(atraso)

            try:
                self.conectar()

                if self.conectado:
                    print("Reconexão realizada com sucesso!")
                    self.iniciar_recebimento()
                    return

            except Exception as e:
                print(f"Falha ao reconectar: {e}")

            tentativas += 1

        print("Rotina de reconexão encerrada.")

    # --------------------------------------------------------------
    
    def _loop_receber(self):
        buffer = b""
        while True:
            try:
                dados = self.socket.recv(4096)
                
                if not dados:
                    self.sinalizar_falha("recv retornou vazio (conexão encerrada)")
                    break

                buffer += dados

                if b"</REA-JET>" in buffer:
                    partes = buffer.split(b"</REA-JET>")

                    for bloco in partes[:-1]:
                        bloco += b"</REA-JET>"

                        texto = bloco.decode("utf-8", errors="ignore")

                        inicio = texto.find("<")
                        if inicio == -1:
                            continue

                        xml_limpo = texto[inicio:]

                        with self._lock:
                            self.buffer.append(xml_limpo)

                    buffer = partes[-1]

            except Exception as e:
                print("Erro recebendo dados:", e)
                self.sinalizar_falha(f"Erro no recv: {e}")     
                break

    # --------------------------------------------------------------
    
    def obter_mensagem(self):
        with self._lock:
            if self.buffer:
                return self.buffer.pop(0)
            return None

