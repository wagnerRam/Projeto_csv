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

        # FILAS
        self.enviados = []       # ordem do CSV (deve ser carregado pelo app após gerar XML)
        self.impressos = []      # códigos registrados como impressos (IMAGESTART / fallback)
        self.lidos = []          # códigos lidos pela câmera (apenas marca SIM/NÃO no relatório)
        self.codigo_lido = None

        self.indice = 0          # contador de IMAGESTART recebidos
        self.on_update = None

        # arquivos / pastas
        base = os.path.dirname(__file__)
        self.pasta_codigos = os.path.join(base, "codigos")
        os.makedirs(self.pasta_codigos, exist_ok=True)
        self.arquivo_relatorio = os.path.join(self.pasta_codigos, "relatorio_final.csv")

        self.pasta_logs = os.path.join(base, "logs")
        os.makedirs(self.pasta_logs, exist_ok=True)
        self.log_xml = os.path.join(self.pasta_logs, "received_xml.log")

        # sincronização de listas
        self._lock = Lock()

        # debug
        self.debug_log = debug_log

        # iniciar thread
        self._iniciar_loop()

    # -------------------------------------------------------------------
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
                    print("Erro ao processar XML (loop):", e)
            else:
                time.sleep(0.01)

    # -------------------------------------------------------------------
    def _log_xml(self, xml):
        if not self.debug_log:
            return
        try:
            with open(self.log_xml, "a", encoding="utf-8") as f:
                f.write(f"\n--- {time.strftime('%Y-%m-%d %H:%M:%S')} ---\n")
                f.write(xml + "\n")
        except Exception as e:
            print("Falha ao gravar log XML:", e)

    # -------------------------------------------------------------------
    def _processar(self, xml):
        # grava no log para inspeção
        self._log_xml(xml)

        # tentar parse
        try:
            root = ET.fromstring(xml)
        except Exception:
            print("XML inválido recebido, ignorado (mal formado):")
            # print parte para debug
            preview = xml[:800].replace("\n", " ")
            print(preview)
            return

        # localizar comando
        cmd = root.find(".//Command")
        if cmd is None:
            # alguns eventos podem vir como top-level sem Command; gravar preview
            if self.debug_log:
                print("XML sem <Command> (preview):", ET.tostring(root, encoding='unicode')[:300])
            return

        nome = cmd.attrib.get("name", "").upper()

        # debug rápido
        if self.debug_log:
            print(f"[REA EVENT] {nome}")

        # tratar eventos principais
        if nome == "IMAGESTART":
            # IMAGESTART: geralmente não carrega Value, então usamos índice
            self._evento_imagestart(cmd, root)
            return

        if nome == "PRINTSTART":
            # tentar extrair código (se presente em alguma implementação)
            self._evento_printstart(cmd, root)
            return

        if nome == "PRINTEND":
            print("[REA] PRINTEND recebido.")
            return

        if nome == "WARNING":
            print("[REA] ⚠ WARNING")
            return

        if nome == "ERROR":
            print("[REA] ❌ ERRO")
            return

        if nome == "MESSAGE":
            print("[REA] Mensagem recebida")
            return

        if nome == "ADDLABELCONTENTACK":
            print("[REA] ACK ADDLABELCONTENT")
            return

    # -------------------------------------------------------------------
    def _try_extract_code_from_command(self, cmd, root):
        """Tenta extrair um código do XML procurando em vários caminhos comuns."""
        # 1) Data/Entry/Value
        v = cmd.findtext(".//Data/Entry/Value")
        if v and v.strip():
            return v.strip()

        # 2) qualquer <Value> no documento
        vals = root.findall(".//Value")
        if vals:
            for node in vals:
                if node.text and node.text.strip():
                    return node.text.strip()

        # 3) Buffer, InternalBuffer, ImageStartData
        for tag in ("Buffer", "InternalBuffer", "ImageStartData"):
            node = cmd.find(".//" + tag)
            if node is not None and node.text and node.text.strip():
                return node.text.strip()

        # 4) tentar pegar texto contido em Data direto
        data_text = cmd.findtext(".//Data")
        if data_text and isinstance(data_text, str) and data_text.strip():
            return data_text.strip()

        return None

    # -------------------------------------------------------------------
    def _evento_printstart(self, cmd, root):
        """PRINTSTART pode não trazer o código. tentamos extrair; se não, logamos."""
        codigo = self._try_extract_code_from_command(cmd, root)
        if codigo:
            with self._lock:
                self.impressos.append(codigo)
            print(f"[REA] PRINTSTART → código detectado: {codigo}")
            self._salvar_relatorio()
            self._callback()
        else:
            print("[REA] PRINTSTART recebido, sem código detectável. Usando fallback por índice (se possível).")

            # fallback: tratar como IMAGESTART (incrementa indice)
            self._evento_imagestart(cmd, root)

    # -------------------------------------------------------------------
    def _evento_imagestart(self, cmd=None, root=None):
        """IMAGESTART: incremento sequencial; preferimos mapear por ordem dos enviados."""
        with self._lock:
            self.indice += 1
            codigo = None
            # preferimos usar a fila "enviados" se disponível
            if len(self.enviados) >= self.indice:
                codigo = self.enviados[self.indice - 1]
            else:
                # tentar extrair do XML (em implementações diferentes)
                if cmd is not None:
                    codigo = self._try_extract_code_from_command(cmd, root)
                if not codigo:
                    codigo = "DESCONHECIDO"

            self.impressos.append(codigo)

        print(f"[REA] IMAGESTART #{self.indice}: {codigo}")

        self._comparar()
        self._callback()
        self._salvar_relatorio()

    # -------------------------------------------------------------------
    def enviar_conteudo(self, codigo):
        """Envia ADDLABELCONTENT (por item). Se você envia em lote via SETLABELCONTENT,
           garanta que app.manager.enviados seja preenchido com o CSV."""
        xml = f"""
<REA-JET>
  <REA-PI version="3.9">
    <Command name="ADDLABELCONTENT" id="10">
      <Data>
        <Entry>
          <Reference>
            <Job>0</Job>
            <Group>Front</Group>
            <Object>serialno</Object>
            <Content>queue</Content>
          </Reference>
          <Value>{codigo}</Value>
        </Entry>
      </Data>
    </Command>
  </REA-PI>
</REA-JET>
"""
        ok = self.conexao.enviar(xml)
        if ok:
            with self._lock:
                self.enviados.append(codigo)
            print(f"[REA] Código enviado → {codigo}")
            self._callback()
            self._salvar_relatorio()
        else:
            print("Falha ao enviar código:", codigo)
        return ok

    # -------------------------------------------------------------------
    def receber_camera(self, codigo):
        """Recebe código lido pela câmera (é chamado pela thread da câmera)."""
        with self._lock:
            self.codigo_lido = codigo
            self.lidos.append(codigo)
        print(f"[CAMERA] Lido: {codigo}")

        self._comparar()
        self._callback()
        self._salvar_relatorio()

    # -------------------------------------------------------------------
    def _comparar(self):
        # compara último impresso com o último lido
        with self._lock:
            if not self.impressos or not self.codigo_lido:
                return
            impresso = self.impressos[-1]
            if impresso == self.codigo_lido:
                print("✔ OK – leitura corresponde à impressão")
            else:
                print(f"❌ ERRO – leitura NÃO corresponde ({impresso} != {self.codigo_lido})")

    # -------------------------------------------------------------------
    def _callback(self):
        if self.on_update:
            # enviar cópias para evitar race conditions no front-end
            with self._lock:
                snapshot = {
                    "enviados": list(self.enviados),
                    "impressos": list(self.impressos),
                    "lidos": list(self.lidos),
                    "lido": self.codigo_lido
                }
            self.on_update(snapshot)

    # -------------------------------------------------------------------
    def _salvar_relatorio(self):
        """Relatório final com colunas: CODIGOS_ENVIADOS ; CODIGOS_IMPRESSOS ; CODIGOS_LIDOS (SIM/NÃO)."""
        with self._lock:
            enviados = list(self.enviados)
            impressos = list(self.impressos)
            lidos = list(self.lidos)

        # garantir que lista enviada define o comprimento
        max_len = max(len(enviados), 1)  # se vazia, ainda queremos criar arquivo com pelo menos 1 linha

        # completar impressos para manter alinhamento visual
        while len(impressos) < max_len:
            impressos.append("")

        linhas = []
        for i in range(max_len):
            codigo_enviado = enviados[i] if i < len(enviados) else ""
            codigo_impresso = impressos[i] if i < len(impressos) else ""
            # LIDO = SIM/NÃO (se o código enviado apareceu na lista de lidos)
            lido_sn = "SIM" if codigo_enviado and (codigo_enviado in lidos) else "NÃO"
            linhas.append({
                "CODIGOS_ENVIADOS": codigo_enviado,
                "CODIGOS_IMPRESSOS": codigo_impresso,
                "CODIGOS_LIDOS": lido_sn
            })

        df = pd.DataFrame(linhas)
        df.to_csv(self.arquivo_relatorio, sep=';', index=False, encoding="utf-8")
        print(f"📄 Relatório atualizado: {self.arquivo_relatorio}")
