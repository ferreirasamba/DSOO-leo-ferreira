from visao.abstract_tela import AbstractTela


class TelaClinica(AbstractTela):
    def mostra_menu(self) -> int:
        return self.le_opcao_menu("CLÍNICAS", ["Cadastrar clínica", "Listar clínicas",
                                               "Alterar clínica", "Excluir clínica"])

    def le_dados_clinica(self) -> dict:
        return self.le_formulario("Dados da clínica", [
            ("nome", "Nome", "texto"),
            ("cidade", "Cidade", "texto"),
            ("descricao", "Descrição", "texto"),
            ("abertura", "Abertura (HH:MM)", "hora"),
            ("fechamento", "Fechamento (HH:MM)", "hora"),
        ])

    def mostra_clinicas(self, clinicas: list):
        self.mostra_lista("Clínicas cadastradas", [
            f"{c.nome} - {c.cidade} | {c.descricao} | {c.abertura:%H:%M} às {c.fechamento:%H:%M}"
            for c in clinicas
        ])
