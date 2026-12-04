from pathlib import Path
import threading

from flask import Flask, jsonify, redirect, render_template, request
from werkzeug.exceptions import RequestEntityTooLarge

from rea_connect.tratamento_csv import gerar_xml

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

app.conexao = None
app.comandos = None
app.manager = None
app.ip_conectado = ""

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_DIR = BASE_DIR / "rea_connect" / "csv_bruto"
CSV_DIR.mkdir(parents=True, exist_ok=True)
CSV_PATH = CSV_DIR / "csv_recebido.csv"


def _componentes_prontos():
    return app.conexao is not None and app.comandos is not None and app.manager is not None


def _erro(mensagem, status=400):
    return jsonify({"status": "erro", "mensagem": mensagem}), status


@app.errorhandler(RequestEntityTooLarge)
def arquivo_muito_grande(_erro):
    return _erro("Arquivo excede o limite permitido de 10 MB.", 413)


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


@app.route("/upload_csv", methods=["POST"])
def upload_csv():
    if not _componentes_prontos():
        return _erro("Aplicação ainda não foi inicializada.", 503)
    arquivo = request.files.get("arquivo")
    if arquivo is None or not arquivo.filename:
        return _erro("Selecione um arquivo CSV.")
    if Path(arquivo.filename).suffix.lower() != ".csv":
        return _erro("Formato inválido. Envie um arquivo .csv.")

    coluna = request.form.get("coluna", "").strip() or None
    try:
        arquivo.save(CSV_PATH)
        caminho_xml, codigos = gerar_xml(CSV_PATH, coluna)
        manager = app.manager
        with manager._lock:
            manager.enviados = codigos
            manager.impressos.clear()
            manager.lidos.clear()
            manager.codigo_lido = None
            manager.indice = 0
            manager.codigos_enviados_ao_rea = False
            manager.label_enviado = False
        return jsonify({
            "status": "processado",
            "mensagem": f"CSV validado: {len(codigos)} códigos carregados.",
            "quantidade": len(codigos),
        })
    except (ValueError, FileNotFoundError) as erro:
        return _erro(str(erro))
    except Exception:
        app.logger.exception("Falha ao processar CSV")
        return _erro("Não foi possível processar o CSV. Verifique o arquivo e tente novamente.", 500)


@app.route("/send_to_rea", methods=["POST"])
def send_to_rea():
    if not _componentes_prontos():
        return _erro("Aplicação ainda não foi inicializada.", 503)
    manager = app.manager
    if not app.conexao.conectado:
        return _erro("Conecte-se ao controlador antes de enviar os códigos.", 409)
    if not manager.enviados:
        return _erro("Carregue e valide um CSV antes do envio.", 409)
    if manager.codigos_enviados_ao_rea:
        return jsonify({"status": "ignorado", "mensagem": "Esta fila já foi enviada."})

    caminho_xml = BASE_DIR / "rea_connect" / "codigo_xml" / "conteudo_setlabelcontent.xml"
    if not caminho_xml.is_file():
        return _erro("Template XML não encontrado. Processe o CSV novamente.", 404)

    try:
        xml = caminho_xml.read_text(encoding="utf-8")
        if not app.comandos.enviar_xml(xml):
            return _erro("Falha ao enviar o template XML.", 502)
        for codigo in manager.enviados:
            if not app.comandos.enviar_addlabelcontent(codigo):
                return _erro("A comunicação falhou durante o envio da fila. Verifique o controlador antes de tentar novamente.", 502)
        manager.codigos_enviados_ao_rea = True
        return jsonify({"status": "enviado", "mensagem": "Fila enviada ao controlador."})
    except Exception:
        app.logger.exception("Falha no envio para o controlador")
        return _erro("Erro durante o envio. Consulte os logs locais.", 500)


@app.route("/connect", methods=["POST"])
def connect():
    if not _componentes_prontos():
        return _erro("Aplicação ainda não foi inicializada.", 503)
    ip = request.form.get("ip", "").strip()
    if not ip:
        return _erro("Informe o endereço IP do controlador.")
    try:
        app.conexao.desconectar()
        app.conexao.host = ip
        app.conexao.conectar()
        if not app.conexao.conectado:
            return _erro("Não foi possível estabelecer conexão com o controlador.", 502)
        app.conexao.iniciar_recebimento()
        app.ip_conectado = ip
        return jsonify({"status": "ok", "mensagem": "Controlador conectado."})
    except Exception:
        app.logger.exception("Erro na conexão TCP/IP")
        return _erro("Falha na conexão. Verifique IP, porta e rede.", 502)


@app.route("/reconnect", methods=["POST"])
def reconnect():
    if not _componentes_prontos():
        return _erro("Aplicação ainda não foi inicializada.", 503)
    ip = app.ip_conectado or app.conexao.host
    if not ip:
        return _erro("Informe o IP do controlador antes de reconectar.")
    try:
        app.conexao.desconectar()
        app.conexao.host = ip
        app.conexao.conectar()
        if not app.conexao.conectado:
            return _erro("Reconexão não realizada.", 502)
        app.conexao.iniciar_recebimento()
        app.ip_conectado = ip
        return jsonify({"status": "ok", "mensagem": "Reconectado ao controlador."})
    except Exception:
        app.logger.exception("Erro ao reconectar")
        return _erro("Falha ao reconectar. Verifique a rede e o controlador.", 502)


@app.route("/start", methods=["POST"])
def start_job():
    if not _componentes_prontos() or not app.conexao.conectado:
        return _erro("Conecte-se ao controlador antes de iniciar.", 409)
    try:
        if not app.comandos.start():
            return _erro("O controlador não confirmou o envio do comando de início.", 502)
        return jsonify({"status": "start_ok", "mensagem": "Comando de início enviado."})
    except Exception:
        app.logger.exception("Erro ao iniciar job")
        return _erro("Não foi possível iniciar o job.", 502)


@app.route("/stop", methods=["POST"])
def stop_job():
    if not _componentes_prontos() or not app.conexao.conectado:
        return _erro("Controlador desconectado.", 409)
    try:
        if not app.comandos.stop():
            return _erro("Não foi possível enviar o comando de parada.", 502)
        return jsonify({"status": "stop_ok", "mensagem": "Comando de parada enviado."})
    except Exception:
        app.logger.exception("Erro ao parar job")
        return _erro("Não foi possível parar o job.", 502)


@app.route("/capturar", methods=["POST"])
def capturar():
    if not _componentes_prontos():
        return _erro("Aplicação ainda não foi inicializada.", 503)
    try:
        from rea_connect.captura_qr import iniciar_camera
        iniciar_camera(app.manager.receber_camera)
        return jsonify({"status": "captura_iniciada", "mensagem": "Captura de QR Code iniciada."})
    except Exception:
        app.logger.exception("Erro ao iniciar câmera")
        return _erro("Não foi possível iniciar a câmera. Confira a configuração local.", 500)


@app.route("/comparar", methods=["POST"])
def comparar():
    if not _componentes_prontos():
        return _erro("Aplicação ainda não foi inicializada.", 503)
    manager = app.manager
    with manager._lock:
        enviados = list(manager.enviados)
        impressos = list(manager.impressos)
        lidos = list(manager.lidos)
    if not enviados:
        return _erro("Nenhuma fila foi carregada.")
    lidos_set = set(lidos)
    resultado = [
        {"codigo": codigo,
         "impresso": i < len(impressos) and impressos[i] == codigo,
         "lido": codigo in lidos_set}
        for i, codigo in enumerate(enviados)
    ]
    return jsonify({
        "status": "comparado",
        "mensagem": f"Comparação concluída: {sum(item['lido'] for item in resultado)} de {len(resultado)} códigos foram lidos.",
        "total": len(resultado),
        "impressos": sum(item["impresso"] for item in resultado),
        "lidos": sum(item["lido"] for item in resultado),
        "resultado": resultado,
    })


@app.route("/api/estado")
def estado_realtime():
    if not _componentes_prontos():
        return jsonify({"status": "inicializando", "ip": "", "enviados": [], "impressos": [], "lidos": [], "lido": None})
    manager = app.manager
    with manager._lock:
        return jsonify({
            "status": "conectado" if app.conexao.conectado else "desconectado",
            "ip": app.ip_conectado,
            "label_enviado": manager.label_enviado,
            "enviados": list(manager.enviados),
            "impressos": list(manager.impressos),
            "lidos": list(manager.lidos),
            "lido": manager.codigo_lido,
        })
