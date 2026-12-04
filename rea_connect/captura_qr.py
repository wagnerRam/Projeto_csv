import cv2
from pyzbar import pyzbar
import os
import threading
import os

# ---------------------------------------------------------------------
# CONFIGURAÇÕES
# ---------------------------------------------------------------------
BASE_DIR = os.path.dirname(__file__)
ARQUIVO_IP = os.path.join(BASE_DIR, "ip_camera.txt")


# ---------------------------------------------------------------------
# FUNÇÃO PARA PEGAR URL DA CÂMERA
# ---------------------------------------------------------------------
def _obter_url_camera():
    url_configurada = os.getenv("CAMERA_URL", "").strip()
    if url_configurada:
        return url_configurada
    if os.path.exists(ARQUIVO_IP):
        with open(ARQUIVO_IP, "r") as f:
            ip = f.read().strip()
            return f"http://{ip}:4747/video"
    else:
        print("ip_camera.txt não encontrado. Usando IP padrão 192.168.1.6")
        return "http://192.168.1.178:4747/video"


# ---------------------------------------------------------------------
# LOOP DE CAPTURA
# ---------------------------------------------------------------------
def _loop_camera(callback):

    url = _obter_url_camera()
    cap = cv2.VideoCapture(url)

    if not cap.isOpened():
        print(f"Não foi possível abrir a câmera em {url}")
        return

    print("Captura de QR iniciada... (pressione ESC para encerrar janela)")

    codigos_detectados = set()

    while True:
        ret, frame = cap.read()
        if not ret:
            print("Erro ao capturar frame da câmera.")
            break

        qrcodes = pyzbar.decode(frame)

        for qrcode in qrcodes:
            codigo = qrcode.data.decode("utf-8").strip()

            if codigo not in codigos_detectados:
                codigos_detectados.add(codigo)
                print(f"QR Detectado: {codigo}")

                if callback:
                    callback(codigo)

            x, y, w, h = qrcode.rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, codigo, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

        cv2.imshow("Camera", frame)

        if cv2.waitKey(1) & 0xFF == 27:
            print("Captura encerrada pelo usuário (ESC)")
            break

    cap.release()
    cv2.destroyAllWindows()
    print("Câmera encerrada.")


# ---------------------------------------------------------------------
# FUNÇÃO PUBLICA: INICIAR CÂMERA EM THREAD
# ---------------------------------------------------------------------
def iniciar_camera(callback):

    print("Iniciando câmera em thread...")

    th = threading.Thread(
        target=_loop_camera,
        args=(callback,),
        daemon=True
    )
    th.start()

    return th
