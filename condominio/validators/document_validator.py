from abc import ABC, abstractmethod
import re


# Padrao Strategy para validacao de CPF e CNPJ
class DocumentValidator(ABC):
    @abstractmethod
    def validate(self, document: str) -> bool:
        pass


class CPFValidator(DocumentValidator):
    def validate(self, document: str) -> bool:
        cpf = re.sub(r'[^0-9]', '', document)

        if len(cpf) != 11 or cpf == cpf[0] * 11:
            return False

        soma = sum(int(cpf[i]) * (10 - i) for i in range(9))
        d1 = (soma * 10) % 11
        if d1 == 10:
            d1 = 0
        if d1 != int(cpf[9]):
            return False

        soma = sum(int(cpf[i]) * (11 - i) for i in range(10))
        d2 = (soma * 10) % 11
        if d2 == 10:
            d2 = 0
        return d2 == int(cpf[10])


class CNPJValidator(DocumentValidator):
    def validate(self, document: str) -> bool:
        cnpj = re.sub(r'[^0-9]', '', document)

        if len(cnpj) != 14 or cnpj == cnpj[0] * 14:
            return False

        pesos1 = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma = sum(int(cnpj[i]) * pesos1[i] for i in range(12))
        d1 = 11 - (soma % 11)
        if d1 >= 10:
            d1 = 0
        if d1 != int(cnpj[12]):
            return False

        pesos2 = [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
        soma = sum(int(cnpj[i]) * pesos2[i] for i in range(13))
        d2 = 11 - (soma % 11)
        if d2 >= 10:
            d2 = 0
        return d2 == int(cnpj[13])


class DocumentValidatorContext:
    def __init__(self, validator: DocumentValidator):
        self._validator = validator

    def set_validator(self, validator: DocumentValidator):
        self._validator = validator

    def validate(self, document: str) -> bool:
        return self._validator.validate(document)
