import os
import pickle
from abc import ABC, abstractmethod

PASTA_DADOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dados")


class _Gravador(pickle.Pickler):
    def __init__(self, arquivo, referencias: dict):
        super().__init__(arquivo, protocol=pickle.HIGHEST_PROTOCOL)
        self.__referencias = referencias

    def persistent_id(self, obj):
        return self.__referencias.get(id(obj))


class _Leitor(pickle.Unpickler):
    def __init__(self, arquivo, resolve_referencia):
        super().__init__(arquivo)
        self.__resolve_referencia = resolve_referencia

    def persistent_load(self, referencia):
        return self.__resolve_referencia(referencia)


class AbstractDAO(ABC):
    __instancias = {}
    __classes = {}

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        AbstractDAO.__classes[cls.__name__] = cls

    def __new__(cls, *args, **kwargs):
        if cls not in AbstractDAO.__instancias:
            AbstractDAO.__instancias[cls] = super().__new__(cls)
        return AbstractDAO.__instancias[cls]

    @abstractmethod
    def __init__(self, nome_arquivo: str):
        if hasattr(self, "_AbstractDAO__cache"):
            return
        self.__arquivo = os.path.join(PASTA_DADOS, nome_arquivo)
        self.__cache = {}
        self.__proxima_chave = 1
        self.__carrega()

    def adiciona(self, obj) -> int:
        if self.chave_de(obj) is not None:
            raise ValueError("Objeto já persistido.")
        chave = self.__proxima_chave
        self.__proxima_chave += 1
        self.__cache[chave] = obj
        self.__grava()
        return chave

    def atualiza(self, obj):
        if self.chave_de(obj) is None:
            raise KeyError("Objeto não persistido.")
        self.__grava()

    def remove(self, obj):
        chave = self.chave_de(obj)
        if chave is None:
            raise KeyError("Objeto não persistido.")
        del self.__cache[chave]
        self.__grava()

    def busca(self, chave: int):
        return self.__cache.get(chave)

    def busca_todos(self) -> list:
        return list(self.__cache.values())

    def chave_de(self, obj):
        for chave, existente in self.__cache.items():
            if existente is obj:
                return chave
        return None

    def __referencias_externas(self) -> dict:
        referencias = {}
        for dao in AbstractDAO.__instancias.values():
            if dao is self or not hasattr(dao, "_AbstractDAO__cache"):
                continue
            for chave, obj in dao.__cache.items():
                referencias[id(obj)] = (type(dao).__name__, chave)
        return referencias

    @staticmethod
    def __resolve_referencia(referencia):
        nome_classe, chave = referencia
        classe = AbstractDAO.__classes.get(nome_classe)
        obj = None if classe is None else classe().busca(chave)
        if obj is None:
            raise pickle.UnpicklingError(f"Referência não encontrada: {nome_classe}[{chave}]")
        return obj

    def __grava(self):
        os.makedirs(PASTA_DADOS, exist_ok=True)
        temporario = self.__arquivo + ".tmp"
        with open(temporario, "wb") as arquivo:
            _Gravador(arquivo, self.__referencias_externas()).dump(
                {"proxima_chave": self.__proxima_chave, "objetos": self.__cache})
        os.replace(temporario, self.__arquivo)

    def __carrega(self):
        if not os.path.exists(self.__arquivo):
            return
        try:
            with open(self.__arquivo, "rb") as arquivo:
                dados = _Leitor(arquivo, AbstractDAO.__resolve_referencia).load()
        except Exception as erro:
            raise RuntimeError(f"Não foi possível ler o arquivo {self.__arquivo}: {erro}") from erro
        self.__proxima_chave = dados["proxima_chave"]
        self.__cache = dados["objetos"]
