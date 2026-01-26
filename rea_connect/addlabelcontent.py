class AddLabelContentController:
    def __init__(self, rea_manager):

        self.rea_manager = rea_manager

        self.fila_codigos = []
        self.indice_atual = 0
        self.job_ativo = False
        self.aguardando_evento = False

    # ---------------------------------------------------------
    # INICIAR JOB DINÂMICO
    # ---------------------------------------------------------
    def iniciar(self, lista_codigos):
        if not lista_codigos:
            print("[ADDLABEL] Nenhum código para enviar.")
            return

        self.fila_codigos = lista_codigos
        self.indice_atual = 0
        self.job_ativo = True
        self.aguardando_evento = False

        print(f"[ADDLABEL] Job iniciado com {len(lista_codigos)} códigos.")

        self._enviar_atual()

    # ---------------------------------------------------------
    # RECEBER EVENTO DO REA
    # ---------------------------------------------------------
    def on_event(self, nome_evento):
        if not self.job_ativo:
            return

        if not self.aguardando_evento:
            return

        if nome_evento not in ("IMAGESTART", "PRINTSTART"):
            return

        codigo_impresso = self.fila_codigos[self.indice_atual]
        print(f"[ADDLABEL] Impressão confirmada: {codigo_impresso}")

        self.indice_atual += 1
        self.aguardando_evento = False

        if self.indice_atual < len(self.fila_codigos):
            self._enviar_atual()
        else:
            self._finalizar()

    # ---------------------------------------------------------
    # ENVIO CONTROLADO
    # ---------------------------------------------------------
    def _enviar_atual(self):
        if not self.job_ativo:
            return

        if self.indice_atual >= len(self.fila_codigos):
            return

        codigo = self.fila_codigos[self.indice_atual]

        print(f"[ADDLABEL] Enviando código: {codigo}")
        self.rea_manager.enviar_addlabelcontent(codigo)

        self.aguardando_evento = True

    # ---------------------------------------------------------
    # FINALIZAR JOB
    # ---------------------------------------------------------
    def _finalizar(self):
        print("[ADDLABEL] Fila de códigos finalizada.")
        self.job_ativo = False
        self.aguardando_evento = False
        self.fila_codigos = []
        self.indice_atual = 0
