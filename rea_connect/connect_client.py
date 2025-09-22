
import socket 
from rea_connect.messages import montar_mensagem

HOST = "169.254.9.228"
PORT = 22171 



def conecta_controlador():

    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))
    print("Conexão estabelecida")

    msg_inicial = s.recv(1024).decode("utf-8")
    print(f"Primeira mensagem do controlador: {msg_inicial}")

    s.sendall(b"\x02REA-PI\x03\n")
    print("Protocolo REA-PI selecionado")

    welcome = s.recv(4096).decode("utf-8")
    print(f"welcome: {welcome}")

    versao = """
    <REA-JET>
    <REA-PI>
    <VersionSelect>
    <Version>3.9</Version>
    </VersionSelect>
    </REA-PI>
    </REA-JET>"""
    s.sendall(montar_mensagem(versao)) 
    resposta = s.recv(4096).decode("utf-8")
    print(f"VersionSelection: {resposta}")

    return s