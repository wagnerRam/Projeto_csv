import xml.etree.ElementTree as ET
import time
import threading
import os
import pandas as pd
from threading import Lock


class REAManager:
    def __init__(self, conexao, comandos, debug_log=True):
        self.conexao = conexao
        self.comandos = comandos

        # =====================================================
        # CONTROLE DE ENVIO
        # =====================================================
        self.codigos_enviados_ao_rea = False
        self.label_enviado = False

        # =====================================================
        # FILAS
        # =====================================================
        self.enviados = []     # vem do CSV
        self.impressos = []    # IMAGESTART
        self.lidos = []        # câmera
        self.codigo_lido = None

        self.indice = 0
        self.on_update = None

        # =====================================================
        # ARQUIVOS / LOGS
        # =====================================================
        base = os.path.dirname(__file__)

        self.pasta_codigos = os.path.join(base, "codigos")
        os.makedirs(self.pasta_codigos, exist_ok=True)
        self.arquivo_relatorio = os.path.join(
            self.pasta_codigos, "relatorio_final.csv"
        )

        self.pasta_logs = os.path.join(base, "logs")
        os.makedirs(self.pasta_logs, exist_ok=True)
        self.log_xml = os.path.join(self.pasta_logs, "received_xml.log")

        self._lock = Lock()
        self.debug_log = debug_log

        # thread de recebimento
        self._iniciar_loop()

    # =====================================================
    # LOOP DE RECEBIMENTO DO REA
    # =====================================================
    def _iniciar_loop(self):
        t = threading.Thread(target=self._loop_receber, daemon=True)
        t.start()

    def _loop_receber(self):
        while True:
            xml = self.conexao.obter_mensagem()
            if xml:
                try:
                    self._processar(xml)
                except Exception as e:
                    print("Erro ao processar XML:", e)
            else:
                time.sleep(0.01)

    # =====================================================
    # LOG XML
    # =====================================================
    def _log_xml(self, xml):
        if not self.debug_log:
            return
        try:
            with open(self.log_xml, "a", encoding="utf-8") as f:
                f.write(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} ---\n")
                f.write(xml + "\n")
        except:
            pass

    # =====================================================
    # PROCESSAMENTO DE EVENTOS
    # =====================================================
    def _processar(self, xml):
        self._log_xml(xml)

        try:
            root = ET.fromstring(xml)
        except Exception:
            print("XML inválido recebido, ignorado:")
            print(xml[:400].replace("\n", " "))
            return

        cmd = root.find(".//Command")
        if cmd is None:
            return

        nome = cmd.attrib.get("name", "").upper()

        # ==============================
        # EVENTO QUE CONTA IMPRESSÃO
        # ==============================
        if nome == "IMAGESTART":
            self._evento_imagestart()
            return

        # ==============================
        # IGNORAR EVENTOS DE CONTROLE
        # ==============================
        if nome in (
            "PRINTSTART",
            "PRINTEND",
            "SETLABELCONTENT",
            "ADDLABELCONTENT",
            "STARTJOB",
            "STOPJOB",
            "SETJOB",
            "SUBSCRIBE",
            "GETCARTRIDGES"
        ):
            return

    # =====================================================
    # EVENTO IMAGESTART (ÚNICO CONTADOR)
    # =====================================================
    def _evento_imagestart(self):
        with self._lock:
            self.indice += 1

            if len(self.enviados) >= self.indice:
                codigo = self.enviados[self.indice - 1]
            else:
                codigo = "DESCONHECIDO"

            self.impressos.append(codigo)

        print(f"[REA] IMAGESTART #{self.indice} → {codigo}")
        self._comparar()
        self._salvar_relatorio()
        self._callback()

    # =====================================================
    # CAMERA
    # =====================================================
    def receber_camera(self, codigo):
        with self._lock:
            self.codigo_lido = codigo
            self.lidos.append(codigo)

        print(f"[CAMERA] Lido: {codigo}")
        self._comparar()
        self._salvar_relatorio()
        self._callback()

    # =====================================================
    # COMPARAÇÃO
    # =====================================================
    def _comparar(self):
        with self._lock:
            if not self.impressos or not self.codigo_lido:
                return

            if self.impressos[-1] == self.codigo_lido:
                print("✔ OK – leitura corresponde")
            else:
                print("❌ ERRO – leitura diferente")

    # =====================================================
    # CALLBACK PARA DASHBOARD
    # =====================================================
    def _callback(self):
        if self.on_update:
            with self._lock:
                snapshot = {
                    "enviados": list(self.enviados),
                    "impressos": list(self.impressos),
                    "lidos": list(self.lidos),
                    "lido": self.codigo_lido
                }
            self.on_update(snapshot)

    # =====================================================
    # RELATÓRIO
    # =====================================================
    def _salvar_relatorio(self):
        with self._lock:
            enviados = list(self.enviados)
            impressos = list(self.impressos)
            lidos = list(self.lidos)

        max_len = max(len(enviados), 1)

        while len(impressos) < max_len:
            impressos.append("")

        linhas = []
        for i in range(max_len):
            env = enviados[i] if i < len(enviados) else ""
            imp = impressos[i] if i < len(impressos) else ""
            lido = "SIM" if env and env in lidos else "NÃO"

            linhas.append({
                "CODIGOS_ENVIADOS": env,
                "CODIGOS_IMPRESSOS": imp,
                "CODIGOS_LIDOS": lido
            })

        pd.DataFrame(linhas).to_csv(
            self.arquivo_relatorio,
            sep=";",
            index=False,
            encoding="utf-8"
        )

        print(f"📄 Relatório atualizado: {self.arquivo_relatorio}")
