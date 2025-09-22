import cv2
from pyzbar import pyzbar
import csv
import os 

url = 'http://192.168.1.124:4747/video'
cap = cv2.VideoCapture(url)

qrcodes_lidos = set()
lista_codigos = []

def captura_codigo():
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        qrcodes = pyzbar.decode(frame)
        for qrcode in qrcodes:
            codigo = qrcode.data.decode("utf-8")

            if codigo not in qrcodes_lidos:
                qrcodes_lidos.add(codigo)

                print(codigo)
            (x, y, w, h) = qrcode.rect
            cv2.rectangle(frame, (x,y), (x+w, y+h), (0,255,0), 2)
            cv2.putText(frame, codigo, (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,255,0), 2)

        cv2.imshow('Camera', frame)

        if cv2.waitKey(1) & 0xFF == 27:
            break

print('\nTodos os QR Codes lidos:', qrcodes_lidos)


def limpar_codigos(qrcodes_lidos):
    codigos = qrcodes_lidos
    for codigo in codigos:
       codigo_limpo = codigo.replace('\r','').replace('\n','')
       lista_codigos.append(codigo_limpo)
    print(f'Codigos salvos: {lista_codigos}')


def salvar_codigo_csv(lista_codigos):
    pasta = os.path.join('codigos')
    os.makedirs(pasta, exist_ok=True)

    caminho = os.path.join(pasta, 'codigos.csv')

    with open(caminho, mode='w', newline='', encoding='utf-8') as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(['CODIGOS LIDOS'])
        for codigo in lista_codigos:
            writer.writerow([codigo])

    print(f'Arquivo salvo em: {caminho}')


if __name__ == '__main__':
    captura_codigo()
    limpar_codigos(qrcodes_lidos)
    salvar_codigo_csv(lista_codigos)



