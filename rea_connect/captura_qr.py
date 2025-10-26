import cv2
from pyzbar import pyzbar
import csv
import os

# === CONFIGURAÇÕES ===
BASE_DIR = os.path.dirname(__file__)
PASTA_SAIDA = os.path.join(BASE_DIR, "codigos")
os.makedirs(PASTA_SAIDA, exist_ok=True)

# Caminho do arquivo de IP
ARQUIVO_IP = os.path.join(BASE_DIR, "ip_camera.txt")

# Lê o IP do arquivo, se existir, senão usa o padrão
if os.path.exists(ARQUIVO_IP):
    with open(ARQUIVO_IP, "r") as f:
        ip_lido = f.read().strip()
        url = f"http://{ip_lido}:4747/video"
else:
    url = "http://192.168.1.6:4747/video"  # valor padrão
    print(f"Arquivo 'ip_camera.txt' não encontrado, usando IP padrão: {url}")

# === CONEXÃO COM A CÂMERA ===
cap = cv2.VideoCapture(url)
if not cap.isOpened():
    print(f"Não foi possível conectar à câmera em {url}")
    exit()

qrcodes_lidos = set()
lista_codigos = []


def captura_codigo():
    print("Iniciando captura de QR Codes...")
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Falha ao capturar o frame da câmera.")
            break

        qrcodes = pyzbar.decode(frame)
        for qrcode in qrcodes:
            codigo = qrcode.data.decode("utf-8").strip()

            if codigo not in qrcodes_lidos:
                qrcodes_lidos.add(codigo)
                print(f"Código detectado: {codigo}")

            # Desenhar o retângulo e o texto
            (x, y, w, h) = qrcode.rect
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame, codigo, (x, y - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        cv2.imshow("Camera", frame)

        # Pressione ESC para encerrar
        if cv2.waitKey(1) & 0xFF == 27:
            print("Captura encerrada pelo usuário.")
            break

    cap.release()
    cv2.destroyAllWindows()


def limpar_codigos(qrcodes_lidos):
    for codigo in qrcodes_lidos:
        codigo_limpo = codigo.replace('\r', '').replace('\n', '')
        lista_codigos.append(codigo_limpo)
    print(f"Códigos processados: {lista_codigos}")


def salvar_codigo_csv(lista_codigos):
    caminho = os.path.join(PASTA_SAIDA, "codigos_lidos.csv")

    with open(caminho, mode='w', newline='', encoding='utf-8') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(['CODIGOS LIDOS'])
        for codigo in lista_codigos:
            writer.writerow([codigo])

    print(f"Arquivo salvo em: {caminho}")


if __name__ == '__main__':
    captura_codigo()
    limpar_codigos(qrcodes_lidos)
    salvar_codigo_csv(lista_codigos)
    print("Processo finalizado com sucesso!")
