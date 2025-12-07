from flask import Flask, render_template, jsonify, request, redirect
import os, threading

app = Flask(__name__)

# Manager será configurado pelo main.py
manager = None


# ----------------------------
# ROTA INICIAL → DASHBOARD
# ----------------------------
@app.route("/")
def home():
    """Redireciona para o dashboard ao abrir o webserver"""
    return redirect("/dashboard")


# ----------------------------
# DASHBOARD
# ----------------------------
@app.route("/dashboard")
def dashboard():
    try:
        return render_template("dashboard.html", active_page="dashboard")
    except Exception as e:
        print(f"❌ Erro ao renderizar dashboard.html: {e}")
        return f"<h3 style='color:red;'>Erro interno: {e}</h3>"


# ----------------------------
# PÁGINA PROJETO CSV
# ----------------------------
@app.route("/projeto_csv")
def projeto_csv():
    try:
        return render_template("projeto_csv.html", active_page="projeto_csv")
    except Exception as e:
        print(f"❌ Erro ao renderizar projeto_csv.html: {e}")
        return f"<h3 style='color:red;'>Erro interno: {e}</h3>"


# ----------------------------
# CONFIGURAÇÕES DA CÂMERA
# ----------------------------
@app.route("/camera")
def camera_config():
    try:
        return render_template("camera.html", active_page="camera")
    except Exception as e:
        print(f"❌ Erro ao renderizar camera.html: {e}")
        return f"<h3 style='color:red;'>Erro interno: {e}</h3>"


# ----------------------------
# ENVIAR IP E CONECTAR
# ----------------------------
@app.route("/connect", methods=["POST"])
def connect():
    ip = request.form.get("ip", "Desconhecido")
    print(f"🔌 Conectando ao REA-PI em {ip}")
    return jsonify({"status": f"Conectado ao controlador em {ip}"})


# ----------------------------
# ENCERRAR WEBSERVER
# ----------------------------
@app.route("/shutdown", methods=["POST", "GET"])
def shutdown():
    print("🛑 Encerrando servidor manualmente...")
    threading.Timer(1.0, lambda: os._exit(0)).start()
    return jsonify({"status": "Servidor encerrado."})


# ----------------------------
# API — ENVIAR CÓDIGO AO REA
# ----------------------------
@app.route("/api/enviar_codigo", methods=["POST"])
def enviar_codigo():
    global manager
    dados = request.json
    codigo = dados.get("codigo")

    if not codigo:
        return jsonify({"erro": "Código não informado"}), 400

    manager.enviar_conteudo(codigo)
    return jsonify({"status": "OK", "codigo": codigo})


# ----------------------------
# API — STATUS DO PROCESSO
# ----------------------------
@app.route("/api/status")
def status_rea():
    global manager
    return jsonify(manager.get_status())


# ----------------------------
# EXECUÇÃO
# ----------------------------
if __name__ == "__main__":
    print("🌐 Iniciando Webserver - Aleusa Brasil...")
    app.run(port=5000, debug=True, use_reloader=False)
