from dao.abstract_dao import AbstractDAO


class TipoAtendimentoDAO(AbstractDAO):
    def __init__(self):
        super().__init__("tipos_atendimento.pkl")
