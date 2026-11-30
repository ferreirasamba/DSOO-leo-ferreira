from visao.abstract_tela import AbstractTela


class TelaProfissional(AbstractTela):
    def mostra_menu(self) -> int:
        return self.le_opcao_menu("PROFISSIONAIS", ["Cadastrar profissional", "Listar profissionais",
                                                     "Alterar profissional", "Excluir profissional"])

    def le_dados_profissional(self) -> dict:
        return self.le_formulario("Dados do profissional", [
            ("nome", "Nome", "texto"),
            ("celular", "Celular", "texto"),
            ("cpf", "CPF", "texto"),
            ("data_nascimento", "Data de nascimento (dd/mm/aaaa)", "data"),
            ("especialidade", "Especialidade", "texto"),
            ("registro", "Registro profissional (ex.: CRM-SC 1234)", "texto"),
        ])

    def mostra_profissionais(self, profissionais: list):
        self.mostra_lista("Profissionais cadastrados", [
            f"{p.nome} - {p.especialidade} ({p.registro}) | CPF {p.cpf} | cel. {p.celular}"
            for p in profissionais
        ])
