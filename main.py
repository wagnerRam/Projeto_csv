import threading
import webbrowser
import time

from webserver.app import app
from rea_connect.connect_client import ConexaoREA
from rea_connect.rea_commands import ComandosREA
from rea_connect.rea_manager import REAManager
from rea_connect.captura_qr import iniciar_camera


def iniciar_web():
    print("🌐 Iniciando servidor web...")
    webbrowser.open("http://127.0.0.1:5000")
    app.run(port=5000, debug=False, use_reloader=False)


def main():
    print("🚀 Iniciando sistema Aleusa Brasil...")

    HOST = "169.254.9.228"
    PORT = 22171

    conexao = ConexaoREA(HOST, PORT)
    conexao.conectar()
    conexao.iniciar_recebimento()

    comandos = ComandosREA(conexao)
    manager = REAManager(conexao, comandos)

    print("✔ Conectado ao Controlador REA-PI.")

    # Registrar manager dentro do Flask
    app.manager = manager

    thread_web = threading.Thread(target=iniciar_web, daemon=True)
    thread_web.start()

    thread_camera = threading.Thread(
        target=iniciar_camera, args=(manager.receber_camera,), daemon=True
    )
    thread_camera.start()

    try:
        while True:
            time.sleep(10)
    except KeyboardInterrupt:
        comandos.stop()


if __name__ == "__main__":
    main()
