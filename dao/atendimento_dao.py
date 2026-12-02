from dao.abstract_dao import AbstractDAO


class AtendimentoDAO(AbstractDAO):
    def __init__(self):
        super().__init__("atendimentos.pkl")
