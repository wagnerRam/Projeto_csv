from rea_connect.connect_client import ConexaoREA
from rea_connect.rea_commands import ComandosREA

def main():
    HOST = "169.254.9.228"
    PORT = 22171

    conexao = ConexaoREA(HOST, PORT)
    conexao.conectar()

    comandos = ComandosREA(conexao)
    while True:
        comando = input("Digite 'start' | 'stop' | 'sair' | 'info' | 'enviar_csv':  ").strip().lower()

        match comando:
            case "start":
                comandos.start()

            case "stop":
                comandos.stop()

            case "info":
                comandos.info()

            case "enviar_csv":
                comandos.enviar_csv()

            case "sair":
                comandos.sair()
                break

            case _:
                print("Comando inválido, tente novamente.")


if __name__ == "__main__":
    main()
