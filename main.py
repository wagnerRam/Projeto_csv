

from rea_connect.rea_commands import enviar_comando
from rea_connect.connect_client import conecta_controlador

if __name__ == "__main__":
    s = conecta_controlador()

    while True:
        comando = input("Digite 'start' | 'stop' | 'sair' | 'info' | 'enviar_csv':  ").strip().lower()
        enviar_comando(s, comando)
