from visao.abstract_tela import AbstractTela


class TelaAtendimento(AbstractTela):
    CAMPOS_ATENDIMENTO = [
        ("data", "Data (dd/mm/aaaa)", "data"),
        ("inicio", "Horário de início (HH:MM)", "hora"),
        ("fim", "Horário de fim (HH:MM)", "hora"),
        ("valor", "Valor do atendimento (R$)", "decimal"),
    ]
    CAMPOS_PROCEDIMENTO = [
        ("descricao", "Descrição", "texto"),
        ("custo", "Custo (R$)", "decimal"),
    ]

    def mostra_menu(self) -> int:
        return self.le_opcao_menu(
            "ATENDIMENTOS",
            ["Agendar atendimento", "Registrar procedimento realizado",
             "Listar atendimentos", "Ver detalhes de um atendimento",
             "Alterar atendimento", "Excluir atendimento",
             "Alterar procedimento", "Excluir procedimento",
             "Listar procedimentos"],
        )

    def le_dados_agendamento(self) -> dict:
        return self.le_formulario("Dados do agendamento", self.CAMPOS_ATENDIMENTO)

    def le_dados_procedimento(self) -> dict:
        return self.le_formulario("Novo procedimento", self.CAMPOS_PROCEDIMENTO)

    def le_dados_edicao_atendimento(self) -> dict:
        return self.le_formulario("Novos dados do atendimento", self.CAMPOS_ATENDIMENTO)

    def le_dados_edicao_procedimento(self) -> dict:
        return self.le_formulario("Novos dados do procedimento", self.CAMPOS_PROCEDIMENTO)

    def seleciona_procedimento(self, atendimento, titulo="Escolha o procedimento"):
        indice = self.escolhe_da_lista(titulo, [str(p) for p in atendimento.procedimentos])
        return None if indice is None else atendimento.procedimentos[indice]

    def mostra_atendimentos(self, atendimentos: list):
        self.mostra_lista("Atendimentos", [str(a) for a in atendimentos])

    def mostra_procedimentos(self, linhas: list):
        self.mostra_lista("Procedimentos realizados", linhas)

    def mostra_detalhes(self, atendimento):
        linhas = [
            str(atendimento),
            f"Total: R$ {atendimento.valor_total} | Pago: R$ {atendimento.valor_pago} "
            f"| Restante: R$ {atendimento.valor_restante}",
            "",
            "Procedimentos:",
        ]
        if not atendimento.procedimentos:
            linhas.append("  (nenhum)")
        for procedimento in atendimento.procedimentos:
            pago = atendimento.valor_pago_procedimento(procedimento)
            restante = atendimento.valor_restante_procedimento(procedimento)
            linhas.append(f"  - {procedimento} | Pago: R$ {pago} | Restante: R$ {restante}")
        linhas += ["", "Pagamentos:"]
        if not atendimento.pagamentos:
            linhas.append("  (nenhum)")
        for pagamento in atendimento.pagamentos:
            linhas.append(f"  - {pagamento}")
        self.mostra_texto("Detalhes do atendimento", "\n".join(linhas))
