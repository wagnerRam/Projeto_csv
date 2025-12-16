class AddLabelContentController:
    def __init__(self, rea_manager):
        """
        rea_manager:
            objeto que sabe enviar XML para o REA
            (ex: tem método enviar_addlabelcontent(valor))
        """
        self.rea_manager = rea_manager

        # estado interno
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

        # envia o primeiro código
        self._enviar_atual()

    # ---------------------------------------------------------
    # RECEBER EVENTO DO REA
    # ---------------------------------------------------------
    def on_event(self, nome_evento):
        """
        Deve ser chamado pelo rea_manager quando chegar:
        IMAGESTART ou PRINTSTART
        """
        if not self.job_ativo:
            return

        if not self.aguardando_evento:
            # evento fora de contexto (ignora)
            return

        if nome_evento not in ("IMAGESTART", "PRINTSTART"):
            return

        # confirmação de uma impressão
        codigo_impresso = self.fila_codigos[self.indice_atual]
        print(f"[ADDLABEL] Impressão confirmada: {codigo_impresso}")

        self.indice_atual += 1
        self.aguardando_evento = False

        # envia próximo, se existir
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

        # agora deve aguardar evento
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
