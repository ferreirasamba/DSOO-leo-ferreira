from dao.abstract_dao import AbstractDAO


class PacienteDAO(AbstractDAO):
    def __init__(self):
        super().__init__("pacientes.pkl")
