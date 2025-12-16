from flask import Flask, render_template, jsonify, request, redirect
import os
import threading

from rea_connect.tratamento_csv import gerar_xml

app = Flask(__name__)

# Objetos injetados pelo main.py
app.conexao = None
app.comandos = None
app.manager = None


# ===========================================================
@app.route("/")
def home():
    return redirect("/dashboard")


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", active_page="dashboard")


@app.route("/projeto_csv")
def projeto_csv():
    return render_template("projeto_csv.html", active_page="projeto_csv")


@app.route("/camera")
def camera_config():
    return render_template("camera.html", active_page="camera")


# ===========================================================
# ETAPA 1 — RECEBE CSV, GERA XML E CARREGA FILA
# ===========================================================
@app.route("/upload_csv", methods=["POST"])
def upload_csv():

    if "arquivo" not in request.files:
        return jsonify({"status": "erro", "mensagem": "Nenhum arquivo enviado"})

    arquivo = request.files["arquivo"]

    if arquivo.filename == "":
        return jsonify({"status": "erro", "mensagem": "Arquivo inválido"})

    caminho_csv = os.path.join("rea_connect", "csv_bruto", "csv_recebido.csv")
    os.makedirs(os.path.dirname(caminho_csv), exist_ok=True)
    arquivo.save(caminho_csv)

    print("📁 CSV salvo em:", caminho_csv)

    try:
        caminho_xml, codigos = gerar_xml()

        # 🔴 RESET TOTAL DO ESTADO
        app.manager.enviados = codigos
        app.manager.impressos.clear()
        app.manager.indice = 0
        app.manager.label_enviado = False   # <<<<<< ESSENCIAL

        print(f"📦 {len(codigos)} códigos carregados no manager")

        return jsonify({
            "status": "processado",
            "mensagem": f"CSV processado ({len(codigos)} códigos)"
        })

    except Exception as e:
        print("Erro ao gerar XML:", e)
        return jsonify({"status": "erro", "mensagem": str(e)})


# ===========================================================
# ETAPA 2 — ENVIA O LABEL PARA O CONTROLADOR (UMA ÚNICA VEZ)
# ===========================================================
@app.route("/send_to_rea", methods=["POST"])
def send_to_rea():
    try:
        print("➡️ send_to_rea acionado")

        if app.manager.codigos_enviados_ao_rea:
            print("⛔ Códigos já enviados. Ignorando.")
            return jsonify({"status": "ignorado"})

        caminho = os.path.join(
            "rea_connect", "codigo_xml", "conteudo_setlabelcontent.xml"
        )

        if not os.path.exists(caminho):
            return jsonify({"status": "erro", "mensagem": "XML não encontrado"})

        with open(caminho, "r", encoding="utf-8") as f:
            xml = f.read()

        print("📤 Enviando SETLABELCONTENT")
        app.comandos.enviar_xml(xml)

        print("📤 Enviando ADDLABELCONTENT (códigos)")
        for codigo in app.manager.enviados:
            app.comandos.enviar_addlabelcontent(codigo)

        app.manager.codigos_enviados_ao_rea = True
        print("✅ ENVIO FINALIZADO COM SUCESSO")

        return jsonify({"status": "enviado"})

    except Exception as e:
        print("❌ ERRO NO send_to_rea:", e)
        return jsonify({"status": "erro", "mensagem": str(e)})


# ===========================================================
# CONEXÃO COM CONTROLADOR
# ===========================================================
@app.route("/connect", methods=["POST"])
def connect():
    ip = request.form.get("ip")

    print(f"🔌 Conectando ao REA-PI em {ip}")

    try:
        if app.conexao.socket:
            app.conexao.desconectar()

        app.conexao.host = ip
        app.conexao.conectar()

        if not app.conexao.conectado:
            return jsonify({
                "status": "erro",
                "mensagem": "Falha ao conectar ao controlador."
            })

        app.conexao.iniciar_recebimento()
        app.ip_conectado = ip

        return jsonify({"status": "ok", "mensagem": "Controlador conectado!"})

    except Exception as e:
        print("Erro na conexão:", e)
        return jsonify({"status": "erro", "mensagem": str(e)})


# ===========================================================
# START / STOP — APENAS HABILITA IMPRESSÃO
# ===========================================================
@app.route("/start", methods=["POST"])
def start_job():
    try:
        app.comandos.start()
        return jsonify({"status": "start_ok"})
    except Exception as e:
        return jsonify({"status": "erro", "mensagem": str(e)})


@app.route("/stop", methods=["POST"])
def stop_job():
    try:
        app.comandos.stop()
        return jsonify({"status": "stop_ok"})
    except Exception as e:
        return jsonify({"status": "erro", "mensagem": str(e)})


# ===========================================================
# CÂMERA
# ===========================================================
@app.route("/capturar", methods=["POST"])
def capturar():
    try:
        from rea_connect.captura_qr import iniciar_camera
        threading.Thread(
            target=iniciar_camera,
            args=(app.manager.receber_camera,),
            daemon=True
        ).start()
        return jsonify({"status": "captura_iniciada"})
    except Exception as e:
        return jsonify({"status": "erro", "mensagem": str(e)}), 500


# ===========================================================
# INFO
# ===========================================================
@app.route("/info", methods=["POST"])
def obter_info():
    try:
        app.comandos.info()
        return jsonify({"status": "info_ok"})
    except Exception as e:
        return jsonify({"status": "erro", "mensagem": str(e)})


# ===========================================================
# STATUS REALTIME
# ===========================================================
@app.route("/api/estado")
def estado_realtime():
    return jsonify({
        "status": "conectado" if app.manager.conexao.conectado else "desconectado",
        "ip": getattr(app, "ip_conectado", ""),
        "label_enviado": app.manager.label_enviado,
        "enviados": app.manager.enviados,
        "impressos": app.manager.impressos,
        "lidos": app.manager.lidos,
        "lido": app.manager.codigo_lido
    })


# ===========================================================
@app.route("/shutdown", methods=["POST", "GET"])
def shutdown():
    threading.Timer(1.0, lambda: os._exit(0)).start()
    return jsonify({"status": "Servidor encerrado"})
