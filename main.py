import os
import threading
import time
import webbrowser
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")

from webserver.app import app
from rea_connect.connect_client import ConexaoREA
from rea_connect.rea_commands import ComandosREA
from rea_connect.rea_manager import REAManager


def iniciar_web():
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))
    print(f"Servidor web disponível em http://{host}:{port}")
    if host in ("127.0.0.1", "localhost"):
        threading.Timer(1.0, lambda: webbrowser.open(f"http://{host}:{port}")).start()
    app.run(host=host, port=port, debug=False, use_reloader=False, threaded=True)


def main():
    host_controlador = os.getenv("CONTROLLER_HOST", "127.0.0.1")
    porta_controlador = int(os.getenv("CONTROLLER_PORT", "22171"))

    conexao = ConexaoREA(host_controlador, porta_controlador)
    comandos = ComandosREA(conexao)
    manager = REAManager(conexao, comandos)

    app.conexao = conexao
    app.comandos = comandos
    app.manager = manager
    app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_BYTES", "10485760"))

    thread_web = threading.Thread(target=iniciar_web, daemon=True)
    thread_web.start()

    try:
        while thread_web.is_alive():
            time.sleep(1)
    except KeyboardInterrupt:
        print("Encerrando aplicação...")
        try:
            if conexao.conectado:
                comandos.stop()
        finally:
            conexao.desconectar()


if __name__ == "__main__":
    main()
