from flask import Flask, render_template, jsonify, request
import os, threading

app = Flask(__name__)

# Manager será configurado pelo main.py
manager = None


# ----------------------------
# ROTAS PÁGINA PRINCIPAL
# ----------------------------
@app.route("/")
def controle():
    """Página principal"""
    try:
        return render_template("controle.html", active_page="controle")
    except Exception as e:
        print(f"❌ Erro ao renderizar controle.html: {e}")
        return f"<h3 style='color:red;'>Erro interno: {e}</h3>"


# ----------------------------
# ROTAS EXISTENTES
# ----------------------------
@app.route("/connect", methods=["POST"])
def connect():
    ip = request.form.get("ip", "Desconhecido")
    print(f"🔌 Conectando ao REA-PI em {ip}")
    return jsonify({"status": f"Conectado ao controlador em {ip}"})


@app.route("/shutdown", methods=["POST"])
def shutdown():
    print("🛑 Encerrando servidor manualmente...")
    threading.Timer(1.0, lambda: os._exit(0)).start()
    return jsonify({"status": "Servidor encerrado."})


# ----------------------------
# NOVO — ENVIAR CÓDIGO AO REA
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
# NOVO — STATUS DO PROCESSO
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
