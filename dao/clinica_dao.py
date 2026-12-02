from dao.abstract_dao import AbstractDAO


class ClinicaDAO(AbstractDAO):
    def __init__(self):
        super().__init__("clinicas.pkl")
