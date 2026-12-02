from controlador.abstract_controlador import AbstractControlador
from dao.tipo_atendimento_dao import TipoAtendimentoDAO
from modelo.tipo_atendimento import TipoAtendimento
from utilidades import ErroDeRegra
from visao.tela_tipo_atendimento import TelaTipoAtendimento


class ControladorTipoAtendimento(AbstractControlador):
    def __init__(self, controlador_sistema):
        if self.inicializado:
            return
        super().__init__(controlador_sistema)
        self.__dao = TipoAtendimentoDAO()
        self.__tela = TelaTipoAtendimento()

    @property
    def tipos(self):
        return self.__dao.busca_todos()

    def abre_tela(self):
        self.executa_menu(self.__tela, {
            1: self.cadastrar, 2: self.listar, 3: self.alterar, 4: self.excluir,
        })

    def cadastrar(self):
        tipo = TipoAtendimento(self.__tela.le_nome_tipo())
        if any(t.nome.lower() == tipo.nome.lower() for t in self.tipos):
            raise ErroDeRegra("Tipo de atendimento já cadastrado.")
        self.__dao.adiciona(tipo)
        self.__tela.mostra_mensagem("Tipo cadastrado!")

    def listar(self):
        self.__tela.mostra_tipos(self.tipos)

    def alterar(self):
        tipo = self.exige_escolha(self.seleciona())
        nome = TipoAtendimento(self.__tela.le_nome_tipo()).nome
        if any(t is not tipo and t.nome.lower() == nome.lower() for t in self.tipos):
            raise ErroDeRegra("Tipo de atendimento já cadastrado.")
        tipo.nome = nome
        self.__dao.atualiza(tipo)
        self.__tela.mostra_mensagem("Tipo de atendimento alterado!")

    def excluir(self):
        tipo = self.exige_escolha(self.seleciona())
        atendimentos = self.controlador_sistema.controlador_atendimento.atendimentos
        if any(a.tipo is tipo for a in atendimentos):
            raise ErroDeRegra("Não é possível excluir um tipo vinculado a atendimentos.")
        if self.__tela.confirma_acao(f"Excluir o tipo {tipo.nome}?"):
            self.__dao.remove(tipo)
            self.__tela.mostra_mensagem("Tipo de atendimento excluído!")

    def seleciona(self):
        tipos = self.tipos
        indice = self.__tela.escolhe_da_lista("Escolha o tipo", [t.nome for t in tipos])
        return None if indice is None else tipos[indice]
