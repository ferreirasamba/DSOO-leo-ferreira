from dao.abstract_dao import AbstractDAO


class ProfissionalDAO(AbstractDAO):
    def __init__(self):
        super().__init__("profissionais.pkl")
