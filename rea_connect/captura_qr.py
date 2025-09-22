import cv2
from pyzbar import pyzbar

url = "http://192.168.1.124:4747/video"
cap = cv2.VideoCapture(url)

qrcodes_lidos = set()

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

    cv2.imshow("Camera", frame)

    if cv2.waitKey(1) & 0xFF == 27:
        break

cap.release()
cv2.destroyAllWindows()


print("\nTodos os QR Codes lidos:", qrcodes_lidos)



