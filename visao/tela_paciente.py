from visao.abstract_tela import AbstractTela


class TelaPaciente(AbstractTela):
    def mostra_menu(self) -> int:
        return self.le_opcao_menu("PACIENTES", ["Cadastrar paciente", "Listar pacientes",
                                                 "Alterar paciente", "Excluir paciente"])

    def le_dados_paciente(self) -> dict:
        return self.le_formulario("Dados do paciente", [
            ("nome", "Nome", "texto"),
            ("celular", "Celular", "texto"),
            ("cpf", "CPF", "texto"),
            ("data_nascimento", "Data de nascimento (dd/mm/aaaa)", "data"),
        ])

    def mostra_pacientes(self, pacientes: list):
        linhas = []
        for p in pacientes:
            linha = (f"{p.nome} | CPF {p.cpf} | cel. {p.celular} | "
                     f"nasc. {p.data_nascimento:%d/%m/%Y}")
            if p.responsavel is not None:
                linha += f" | responsável: {p.responsavel.nome}"
            linhas.append(linha)
        self.mostra_lista("Pacientes cadastrados", linhas)
