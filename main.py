# import os
# import threading
# import time
# import webbrowser
# from pathlib import Path

# from dotenv import load_dotenv

# load_dotenv(Path(__file__).resolve().parent / ".env")

# from webserver.app import app
# from rea_connect.connect_client import ConexaoREA
# from rea_connect.rea_commands import ComandosREA
# from rea_connect.rea_manager import REAManager


# def iniciar_web():
#     host = os.getenv("FLASK_HOST", "127.0.0.1")
#     port = int(os.getenv("FLASK_PORT", "5000"))
#     print(f"Servidor web disponível em http://{host}:{port}")
#     if host in ("127.0.0.1", "localhost"):
#         threading.Timer(1.0, lambda: webbrowser.open(f"http://{host}:{port}")).start()
#     app.run(host=host, port=port, debug=False, use_reloader=False, threaded=True)


# def main():
#     host_controlador = os.getenv("CONTROLLER_HOST", "127.0.0.1")
#     porta_controlador = int(os.getenv("CONTROLLER_PORT", "22171"))

#     conexao = ConexaoREA(host_controlador, porta_controlador)
#     comandos = ComandosREA(conexao)
#     manager = REAManager(conexao, comandos)

#     app.conexao = conexao
#     app.comandos = comandos
#     app.manager = manager
#     app.config["MAX_CONTENT_LENGTH"] = int(os.getenv("MAX_UPLOAD_BYTES", "10485760"))

#     thread_web = threading.Thread(target=iniciar_web, daemon=True)
#     thread_web.start()

#     try:
#         while thread_web.is_alive():
#             time.sleep(1)
#     except KeyboardInterrupt:
#         print("Encerrando aplicação...")
#         try:
#             if conexao.conectado:
#                 comandos.stop()
#         finally:
#             conexao.desconectar()


# if __name__ == "__main__":
#     main()


import os
import sys
import time
import socket
import threading
import subprocess
import webbrowser
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR / "frontend"

load_dotenv(BASE_DIR / ".env")

from webserver.app import app
from rea_connect.connect_client import ConexaoREA
from rea_connect.rea_commands import ComandosREA
from rea_connect.rea_manager import REAManager


def porta_disponivel(host, port):
    """Verifica se a porta está disponível para conexão."""
    try:
        with socket.create_connection((host, port), timeout=1):
            return True
    except OSError:
        return False


def iniciar_flask():
    host = os.getenv("FLASK_HOST", "127.0.0.1")
    port = int(os.getenv("FLASK_PORT", "5000"))

    print(f"Backend Flask: http://{host}:{port}")

    app.run(
        host=host,
        port=port,
        debug=False,
        use_reloader=False,
        threaded=True
    )


def iniciar_next():
    npm = "npm.cmd" if os.name == "nt" else "npm"

    comando = [
        npm,
        "run",
        "dev",
        "--",
        "--hostname",
        "127.0.0.1",
        "--port",
        "3000"
    ]

    print("Iniciando frontend Next.js...")

    return subprocess.Popen(
        comando,
        cwd=FRONTEND_DIR,
        shell=(os.name == "nt")
    )


def aguardar_next(processo, timeout=60):
    """Aguarda o Next.js responder antes de abrir o navegador."""
    inicio = time.time()

    while time.time() - inicio < timeout:
        if processo.poll() is not None:
            raise RuntimeError(
                "O servidor Next.js foi encerrado durante a inicialização."
            )

        if porta_disponivel("127.0.0.1", 3000):
            return True

        time.sleep(1)

    raise TimeoutError(
        "O Next.js não ficou disponível dentro do tempo esperado."
    )


def encerrar_next(processo):
    if processo is None or processo.poll() is not None:
        return

    print("Encerrando frontend Next.js...")

    processo.terminate()

    try:
        processo.wait(timeout=10)
    except subprocess.TimeoutExpired:
        processo.kill()
        processo.wait()


def main():
    host_controlador = os.getenv(
        "CONTROLLER_HOST",
        "127.0.0.1"
    )

    porta_controlador = int(
        os.getenv("CONTROLLER_PORT", "22171")
    )

    flask_host = os.getenv("FLASK_HOST", "127.0.0.1")
    flask_port = int(os.getenv("FLASK_PORT", "5000"))

    conexao = ConexaoREA(host_controlador, porta_controlador)
    comandos = ComandosREA(conexao)
    manager = REAManager(conexao, comandos)

    app.conexao = conexao
    app.comandos = comandos
    app.manager = manager

    app.config["MAX_CONTENT_LENGTH"] = int(
        os.getenv("MAX_UPLOAD_BYTES", "10485760")
    )

    processo_next = None
    thread_flask = None

    try:
        if not FRONTEND_DIR.is_dir():
            raise FileNotFoundError(
                f"Pasta do frontend não encontrada: {FRONTEND_DIR}"
            )

        if not (FRONTEND_DIR / "package.json").is_file():
            raise FileNotFoundError(
                "package.json não encontrado dentro de frontend."
            )

        if porta_disponivel("127.0.0.1", 3000):
            raise RuntimeError(
                "A porta 3000 já está sendo utilizada. "
                "Encerre o outro servidor Next.js antes de continuar."
            )

        if porta_disponivel(flask_host, flask_port):
            raise RuntimeError(
                f"A porta Flask {flask_port} já está sendo utilizada."
            )

        thread_flask = threading.Thread(
            target=iniciar_flask,
            daemon=True
        )
        thread_flask.start()

        processo_next = iniciar_next()

        aguardar_next(processo_next)

        print("\nSistema Aleusa Brasil iniciado!")
        print("Frontend: http://127.0.0.1:3000")
        print(f"Backend:  http://{flask_host}:{flask_port}")
        print("\nPressione Ctrl + C para encerrar.\n")

        webbrowser.open("http://127.0.0.1:3000")

        while thread_flask.is_alive():
            if processo_next.poll() is not None:
                raise RuntimeError(
                    "O servidor Next.js foi encerrado inesperadamente."
                )

            time.sleep(1)

    except KeyboardInterrupt:
        print("\nEncerrando sistema...")

    finally:
        encerrar_next(processo_next)

        try:
            if conexao.conectado:
                comandos.stop()
        except Exception as erro:
            print(f"Aviso ao parar controlador: {erro}")

        try:
            conexao.desconectar()
        except Exception as erro:
            print(f"Aviso ao desconectar controlador: {erro}")

        print("Sistema encerrado.")


if __name__ == "__main__":
    main()
