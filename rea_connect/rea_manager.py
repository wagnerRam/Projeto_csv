import xml.etree.ElementTree as ET
import time
import threading


class REAManager:
    def __init__(self, conexao, comandos):
        self.conexao = conexao
        self.comandos = comandos

        # Filas de trabalho
        self.enviados = []       # códigos enviados ao REA-PI
        self.impressos = []      # códigos impressos (ImageStart)
        self.codigo_lido = None  # código lido pela câmera

        self.indice = 0          # índice de impressão
        self.on_update = None    # callback opcional p/ webserver

        # Iniciar thread de processamento assíncrono
        self._iniciar_loop()

    # -------------------------------------------------------------------
    def _iniciar_loop(self):
        """Inicia thread que monitora mensagens XML do REA-PI."""
        t = threading.Thread(target=self._loop_receber, daemon=True)
        t.start()

    # -------------------------------------------------------------------
    def _loop_receber(self):
        """Loop eficiente que consome mensagens sem travar CPU."""
        while True:
            xml = self.conexao.obter_mensagem()

            if xml:
                self._processar(xml)
            else:
                time.sleep(0.01)  # evita CPU 100%

    # -------------------------------------------------------------------
    def _processar(self, xml):
        """Processa um XML vindo do REA-PI."""
        try:
            root = ET.fromstring(xml)
        except:
            print("XML inválido recebido, ignorado:")
            print(xml)
            return

        cmd = root.find(".//Command")
        if cmd is None:
            return

        nome = cmd.attrib.get("name", "").upper()

        # ------------------------------------------------------------------
        # EVENTOS OFICIAIS DO PROTOCOLO REA-PI 3.9
        # ------------------------------------------------------------------

        if nome == "IMAGESTART":
            self._evento_imagestart()
            return

        if nome == "PRINTSTART":
            self._evento_printstart()
            return

        if nome == "PRINTEND":
            self._evento_printend()
            return

        if nome == "WARNING":
            self._evento_warning(cmd)
            return

        if nome == "ERROR":
            self._evento_error(cmd)
            return

        if nome == "MESSAGE":
            self._evento_message(cmd)
            return

        if nome == "ADDLABELCONTENTACK":
            self._evento_ack()
            return

    # ==============================================================
    # EVENTOS DO PROTOCOLO
    # ==============================================================

    def _evento_printstart(self):
        print("[REA] → PRINTSTART (início da impressão)")

    def _evento_printend(self):
        print("[REA] → PRINTEND (término da impressão)")

    def _evento_message(self, cmd):
        texto = cmd.findtext(".//Text", default="(sem texto)")
        print(f"[REA] Mensagem: {texto}")

    def _evento_warning(self, cmd):
        texto = cmd.findtext(".//Text", default="(sem texto)")
        print(f"[REA] ⚠ WARNING: {texto}")

    def _evento_error(self, cmd):
        texto = cmd.findtext(".//Text", default="(sem texto)")
        print(f"[REA] ❌ ERRO: {texto}")

    def _evento_ack(self):
        print("[REA] ACK recebido para ADDLABELCONTENT")

    # ==============================================================
    # EVENTO PRINCIPAL POR ETIQUETA
    # ==============================================================

    def _evento_imagestart(self):
        """Chamado toda vez que o REA-PI imprime 1 etiqueta."""
        self.indice += 1

        try:
            codigo = self.enviados[self.indice - 1]
        except:
            codigo = "DESCONHECIDO"

        print(f"[REA] IMAGESTART #{self.indice}: {codigo}")

        self.impressos.append(codigo)

        self._comparar()
        self._callback()

    # ==============================================================
    # ENVIO DE CONTEÚDO PARA IMPRESSÃO
    # ==============================================================

    def enviar_conteudo(self, codigo):
        """Envia ADDLABELCONTENT para o REA-PI."""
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

        self.conexao.enviar(xml)
        self.enviados.append(codigo)

        print(f"[REA] Código enviado → {codigo}")
        self._callback()

    # ==============================================================
    # LEITURA DA CÂMERA
    # ==============================================================

    def receber_camera(self, codigo):
        """Recebe código lido pela câmera."""
        self.codigo_lido = codigo
        print(f"[CAMERA] Lido: {codigo}")

        self._comparar()
        self._callback()

    # ==============================================================
    # COMPARAÇÃO ENTRE IMPRESSO x LIDO
    # ==============================================================

    def _comparar(self):
        if not self.impressos or not self.codigo_lido:
            return

        impresso = self.impressos[-1]

        if impresso == self.codigo_lido:
            print("✔ OK – leitura corresponde à impressão")
        else:
            print(f"❌ ERRO – leitura NÃO corresponde ({impresso} != {self.codigo_lido})")

    # ==============================================================
    # ENVIO PARA O WEBSERVER
    # ==============================================================

    def _callback(self):
        if self.on_update:
            self.on_update({
                "enviados": self.enviados,
                "impressos": self.impressos,
                "lido": self.codigo_lido
            })
