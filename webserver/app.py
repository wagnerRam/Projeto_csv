from flask import Flask, render_template, request, jsonify
from rea_connect.connect_client import ConexaoREA

app = Flask(__name__)

conexao_global = None


@app.route('/')
def index():
    return render_template('index.html')


# ===== ROTAS =====

@app.route('/connect', methods=['POST'])
def connect():
    global conexao_global
    ip = request.form.get('ip')
    porta = 22171

    if not ip:
        return jsonify({'status': 'Erro: IP não informado.'})

    try:
        conexao_global = ConexaoREA(ip, porta)
        conexao_global.conectar()

        if conexao_global.conectado:
            return jsonify({'status': f'Conectado com sucesso ao IP {ip}.'})
        else:
            return jsonify({'status': 'Falha ao conectar. Verifique o IP ou o equipamento.'})
    except Exception as e:
        return jsonify({'status': f'Erro durante a conexão: {e}'})


@app.route('/reconnect', methods=['POST'])
def reconnect():
    global conexao_global
    if not conexao_global:
        return jsonify({'status': 'Nenhuma conexão ativa para reconectar.'})

    conexao_global.reconectar()
    if conexao_global.conectado:
        return jsonify({'status': 'Reconectado com sucesso.'})
    else:
        return jsonify({'status': 'Falha na tentativa de reconexão.'})


@app.route('/disconnect', methods=['POST'])
def disconnect():
    global conexao_global
    if conexao_global:
        conexao_global.desconectar()
        conexao_global = None
        return jsonify({'status': 'Conexão encerrada com o controlador.'})
    return jsonify({'status': 'Nenhuma conexão ativa.'})


@app.route('/sendcsv', methods=['POST'])
def send_csv():
    import os
    from rea_connect.tratamento_csv import gerar_xml

    # Obtém o arquivo enviado
    arquivo = request.files.get('csv')
    if not arquivo:
        return jsonify({'status': 'Nenhum arquivo CSV enviado.'})

    # Caminho da pasta onde o CSV bruto será salvo
    base_dir = os.path.join(os.path.dirname(__file__), '..', 'rea_connect', 'csv_bruto')
    os.makedirs(base_dir, exist_ok=True)

    # Nome fixo para o CSV bruto
    caminho_csv = os.path.join(base_dir, 'csv_recebido.csv')
    arquivo.save(caminho_csv)

    # Gera o XML automaticamente após o upload
    try:
        xml_path = gerar_xml()
        return jsonify({'status': f'CSV recebido e XML gerado com sucesso em: {xml_path}'})
    except Exception as e:
        return jsonify({'status': f'Erro ao gerar XML: {e}'})

@app.route('/comparar', methods=['POST'])
def comparar():
    from rea_connect.tratamento_csv import comparar_codigos

    try:
        comparar_codigos()
        return jsonify({'status': 'Comparação concluída! Arquivo resultado_comparacao.csv gerado com sucesso.'})
    except Exception as e:
        return jsonify({'status': f'Erro durante a comparação: {e}'})


@app.route('/capturar', methods=['POST'])
def capturar_codigos():
    import threading
    import os
    import subprocess
    import sys  # ✅ necessário para pegar o Python da venv

    def executar_captura():
        caminho_script = os.path.join(os.path.dirname(__file__), '..', 'rea_connect', 'captura_qr.py')
        try:
            # Usa o mesmo Python que está executando o Flask (.venv)
            subprocess.run([sys.executable, caminho_script], check=True)
        except subprocess.CalledProcessError as e:
            print(f"Erro ao executar captura_qr.py: {e}")

    try:
        # Executa em uma thread separada pra não travar o servidor Flask
        thread = threading.Thread(target=executar_captura)
        thread.start()
        return jsonify({'status': 'Captura de QR Codes iniciada. A janela da câmera será aberta.'})
    except Exception as e:
        return jsonify({'status': f'Erro ao iniciar captura: {e}'})



if __name__ == '__main__':
    app.run(debug=True)
