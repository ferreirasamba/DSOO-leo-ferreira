from datetime import date
from controlador.abstract_controlador import AbstractControlador
from dao.paciente_dao import PacienteDAO
from modelo.paciente import Paciente
from utilidades import ErroDeRegra
from visao.tela_paciente import TelaPaciente


class ControladorPaciente(AbstractControlador):
    def __init__(self, controlador_sistema):
        if self.inicializado:
            return
        super().__init__(controlador_sistema)
        self.__dao = PacienteDAO()
        self.__tela = TelaPaciente()

    @property
    def pacientes(self):
        return self.__dao.busca_todos()

    def abre_tela(self):
        self.executa_menu(self.__tela, {
            1: self.cadastrar, 2: self.listar, 3: self.alterar, 4: self.excluir,
        })

    def cadastrar(self):
        dados = self.__tela.le_dados_paciente()
        paciente = Paciente(dados["nome"], dados["celular"], dados["cpf"], dados["data_nascimento"])

        if any(p.cpf == paciente.cpf for p in self.pacientes):
            raise ErroDeRegra("Já existe paciente com esse CPF.")

        if not paciente.pode_atender_sozinho(date.today()):
            self.__tela.mostra_mensagem("Paciente menor de 18 anos: informe o responsável.")
            responsavel = self.__escolhe_responsavel()
            if responsavel is not None:
                paciente.definir_responsavel(responsavel)

        self.__dao.adiciona(paciente)
        self.__tela.mostra_mensagem("Paciente cadastrado!")

    def __escolhe_responsavel(self, dependente=None):
        adultos = [p for p in self.pacientes
                   if p is not dependente and p.pode_atender_sozinho(date.today())]
        indice = self.__tela.escolhe_da_lista(
            "Responsável (0 = sem responsável por enquanto)", [str(p) for p in adultos])
        return None if indice is None else adultos[indice]

    def listar(self):
        self.__tela.mostra_pacientes(self.pacientes)

    def alterar(self):
        paciente = self.exige_escolha(self.seleciona())
        dados = self.__tela.le_dados_paciente()
        atualizado = Paciente(dados["nome"], dados["celular"], dados["cpf"],
                              dados["data_nascimento"])
        if any(p is not paciente and p.cpf == atualizado.cpf for p in self.pacientes):
            raise ErroDeRegra("Já existe paciente com esse CPF.")
        atendimentos = self.controlador_sistema.controlador_atendimento.atendimentos
        dependentes = [p for p in self.pacientes if p.responsavel is paciente]
        menor_hoje = not atualizado.pode_atender_sozinho(date.today())
        if (menor_hoje and any(not d.pode_atender_sozinho(date.today()) for d in dependentes)) \
                or any(a.paciente in dependentes
                       and not a.paciente.pode_atender_sozinho(a.data)
                       and atualizado.idade_em(a.data) < 18
                       for a in atendimentos):
            raise ErroDeRegra("Este paciente é responsável por um menor e precisa ser maior de idade.")
        responsavel = paciente.responsavel
        if not atualizado.pode_atender_sozinho(date.today()):
            if responsavel is None or not responsavel.pode_atender_sozinho(date.today()):
                self.__tela.mostra_mensagem("Paciente menor de 18 anos: informe o responsável.")
                responsavel = self.__escolhe_responsavel(paciente)
            if responsavel is not None:
                atualizado.definir_responsavel(responsavel)
        if any(a.paciente is paciente and not atualizado.pode_atender_sozinho(a.data)
               and (atualizado.responsavel is None
                    or atualizado.responsavel.idade_em(a.data) < 18)
               for a in atendimentos):
            raise ErroDeRegra("A alteração deixaria um atendimento sem responsável maior de idade.")
        paciente.nome = atualizado.nome
        paciente.celular = atualizado.celular
        paciente.cpf = atualizado.cpf
        paciente.data_nascimento = atualizado.data_nascimento
        paciente.responsavel = atualizado.responsavel
        self.__dao.atualiza(paciente)
        self.__tela.mostra_mensagem("Paciente alterado!")

    def excluir(self):
        paciente = self.exige_escolha(self.seleciona())
        atendimentos = self.controlador_sistema.controlador_atendimento.atendimentos
        if any(a.paciente is paciente for a in atendimentos):
            raise ErroDeRegra("Não é possível excluir um paciente vinculado a atendimentos.")
        if any(p.responsavel is paciente for p in self.pacientes):
            raise ErroDeRegra("Não é possível excluir uma pessoa responsável por pacientes.")
        if self.__tela.confirma_acao(f"Excluir o paciente {paciente.nome}?"):
            self.__dao.remove(paciente)
            self.__tela.mostra_mensagem("Paciente excluído!")

    def seleciona(self):
        pacientes = self.pacientes
        indice = self.__tela.escolhe_da_lista("Escolha o paciente", [str(p) for p in pacientes])
        return None if indice is None else pacientes[indice]
