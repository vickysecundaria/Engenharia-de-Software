from abc import ABC, abstractmethod


class Pessoa(ABC):
    @abstractmethod
    def get_nome(self) -> str:
        pass

    @abstractmethod
    def get_documento(self) -> str:
        pass

    @abstractmethod
    def get_email(self) -> str:
        pass

    @abstractmethod
    def get_telefone(self) -> str:
        pass
