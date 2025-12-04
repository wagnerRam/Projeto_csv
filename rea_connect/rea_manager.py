import xml.etree.ElementTree as ET

class REAManager:
    def __init__(self, conexao, comandos):
        self.conexao = conexao
        self.comandos = comandos

        # Filas
        self.enviados = []     # códigos enviados ao REA
        self.impressos = []    # códigos que tiveram IMAGESTART
        self.codigo_lido = None

        # índices
        self.indice = 0

        # callback opcional p/ webserver
        self.on_update = None

        # Iniciar thread de captura assíncrona
        self._iniciar_loop()

    # -------------------------------------------------------------------
    def _iniciar_loop(self):
        """Loop que monitora mensagens recebidas do ConexaoREA."""
        import threading
        thread = threading.Thread(target=self._loop_receber, daemon=True)
        thread.start()

    # -------------------------------------------------------------------
    def _loop_receber(self):
        """Processa eventos IMAGESTART enviados pelo REA."""
        while True:
            xml = self.conexao.obter_mensagem()
            if not xml:
                continue
            self._processar(xml)

    # -------------------------------------------------------------------
    def _processar(self, xml):
        """Identifica e trata o evento IMAGESTART."""
        try:
            root = ET.fromstring(xml)
            cmd = root.find(".//Command")

            if cmd is None:
                return

            nome = cmd.attrib.get("name", "")

            if nome == "IMAGESTART":
                self._evento_imagestart()

        except Exception as e:
            print("Erro ao processar XML:", e)

    # -------------------------------------------------------------------
    def _evento_imagestart(self):
        """Chamado sempre que o REA imprimir 1 etiqueta."""
        self.indice += 1

        try:
            codigo = self.enviados[self.indice - 1]
        except:
            codigo = "DESCONHECIDO"

        print(f"[REA] IMAGESTART #{self.indice}: {codigo}")
        self.impressos.append(codigo)

        self._comparar()
        self._callback()

    # -------------------------------------------------------------------
    def enviar_conteudo(self, codigo):
        """Envia ADDLABELCONTENT para o REA."""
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

    # -------------------------------------------------------------------
    def receber_camera(self, codigo):
        """Chamada pelo módulo câmera quando QR code for lido."""
        self.codigo_lido = codigo
        print(f"[CAMERA] Lido: {codigo}")
        self._comparar()
        self._callback()

    # -------------------------------------------------------------------
    def _comparar(self):
        """Valida o último código IMPRESSO com o LIDO."""
        if not self.impressos or not self.codigo_lido:
            return

        ultimo_impresso = self.impressos[-1]

        if ultimo_impresso == self.codigo_lido:
            print("✔ OK – leitura corresponde à impressão")
        else:
            print("❌ ERRO – leitura NÃO corresponde")

    # -------------------------------------------------------------------
    def _callback(self):
        if self.on_update:
            self.on_update({
                "enviados": self.enviados,
                "impressos": self.impressos,
                "lido": self.codigo_lido
            })
