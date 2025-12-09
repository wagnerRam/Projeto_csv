from flask import Flask, render_template, jsonify, request, redirect
import os, threading

app = Flask(__name__)

# Objetos injetados pelo main.py
app.conexao = None
app.comandos = None
app.manager = None


# ------------------------------
@app.route("/")
def home():
    return redirect("/dashboard")


# ------------------------------
@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html", active_page="dashboard")


# ------------------------------
@app.route("/projeto_csv")
def projeto_csv():
    return render_template("projeto_csv.html", active_page="projeto_csv")


# ------------------------------
@app.route("/camera")
def camera_config():
    return render_template("camera.html", active_page="camera")


# ------------------------------
@app.route("/connect", methods=["POST"])
def connect():
    ip = request.form.get("ip", None)
    print(f"🔌 Conectando ao REA-PI em {ip}")

    if not app.conexao:
        return jsonify({"status": "Erro: objeto conexao não inicializado"}), 500

    try:
        app.conexao.desconectar()
        app.conexao.host = ip
        app.conexao.conectar()
        app.conexao.iniciar_recebimento()
        return jsonify({"status": f"Conectado ao REA-PI em {ip}"})
    except Exception as e:
        print("Erro ao conectar:", e)
        return jsonify({"status": f"Erro ao conectar: {e}"}), 500


# ------------------------------
@app.route("/start", methods=["POST"])
def start_job():
    if not app.comandos:
        return jsonify({"erro": "ComandosREA não inicializado"}), 500
    try:
        app.comandos.start()
        return jsonify({"status": "start_ok"})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


# ------------------------------
@app.route("/stop", methods=["POST"])
def stop_job():
    if not app.comandos:
        return jsonify({"erro": "ComandosREA não inicializado"}), 500
    try:
        app.comandos.stop()
        return jsonify({"status": "stop_ok"})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


# ------------------------------
@app.route("/sendcsv", methods=["POST"])
def send_csv():
    if not app.comandos:
        return jsonify({"erro": "ComandosREA não inicializado"}), 500
    try:
        app.comandos.enviar_csv()
        return jsonify({"status": "csv_ok"})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500


# ------------------------------
@app.route("/info", methods=["POST"])
def obter_info():
    if not app.comandos:
        return jsonify({"erro": "ComandosREA não inicializado"}), 500
    try:
        app.comandos.info()
        return jsonify({"status": "info_ok"})
    except Exception as e:
        return jsonify({"erro": str(e)}), 500

@app.route("/api/estado")
def estado_realtime():
    if not app.manager:
        return jsonify({"status": "desconectado"})

    return jsonify({
        "status": "conectado" if app.manager.conexao.conectado else "desconectado",
        "enviados": app.manager.enviados,
        "impressos": app.manager.impressos,
        "lido": app.manager.codigo_lido
    })


# ------------------------------
@app.route("/shutdown", methods=["POST", "GET"])
def shutdown():
    threading.Timer(1.0, lambda: os._exit(0)).start()
    return jsonify({"status": "Servidor encerrado."})
