"""
Testes unitarios do projeto Condominio (Grupo 3)
Dupla que especificou os testes: Lais Lavoura e Larissa Pereira
"""

import sys
import os
import unittest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from validators.document_validator import (
    CPFValidator,
    CNPJValidator,
    DocumentValidatorContext,
)


def _validar_email(email: str) -> bool:
    partes = email.split('@')
    if len(partes) != 2:
        return False
    return '.' in partes[1] and len(partes[1]) > 2


# Testes do AC8.2 - Validacao de CPF (Strategy)
class TestCPFValidator(unittest.TestCase):
    def setUp(self):
        self.validator = CPFValidator()

    def test_cpf_valido_sem_mascara(self):
        self.assertTrue(self.validator.validate("52998224725"))

    def test_cpf_valido_com_mascara(self):
        self.assertTrue(self.validator.validate("529.982.247-25"))

    def test_cpf_invalido_digito_verificador_errado(self):
        self.assertFalse(self.validator.validate("52998224726"))

    def test_cpf_sequencia_repetida(self):
        self.assertFalse(self.validator.validate("11111111111"))

    def test_cpf_tamanho_incorreto_curto(self):
        self.assertFalse(self.validator.validate("1234567"))

    def test_cpf_tamanho_incorreto_longo(self):
        self.assertFalse(self.validator.validate("529982247251"))

    def test_cpf_vazio(self):
        self.assertFalse(self.validator.validate(""))

    def test_cpf_apenas_letras(self):
        self.assertFalse(self.validator.validate("abcdefghijk"))


# Testes do AC8.2 - Validacao de CNPJ (Strategy)
class TestCNPJValidator(unittest.TestCase):
    def setUp(self):
        self.validator = CNPJValidator()

    def test_cnpj_valido_sem_mascara(self):
        self.assertTrue(self.validator.validate("11222333000181"))

    def test_cnpj_valido_com_mascara(self):
        self.assertTrue(self.validator.validate("11.222.333/0001-81"))

    def test_cnpj_digito_verificador_errado(self):
        self.assertFalse(self.validator.validate("11222333000182"))

    def test_cnpj_sequencia_repetida(self):
        self.assertFalse(self.validator.validate("00000000000000"))

    def test_cnpj_tamanho_incorreto(self):
        self.assertFalse(self.validator.validate("1122233300018"))

    def test_cnpj_vazio(self):
        self.assertFalse(self.validator.validate(""))


# Testes do contexto Strategy (troca de validador)
class TestDocumentValidatorContext(unittest.TestCase):
    def test_contexto_com_cpf_valido(self):
        ctx = DocumentValidatorContext(CPFValidator())
        self.assertTrue(ctx.validate("529.982.247-25"))

    def test_contexto_com_cnpj_valido(self):
        ctx = DocumentValidatorContext(CNPJValidator())
        self.assertTrue(ctx.validate("11.222.333/0001-81"))

    def test_troca_de_estrategia(self):
        ctx = DocumentValidatorContext(CPFValidator())
        self.assertFalse(ctx.validate("11222333000181"))

        ctx.set_validator(CNPJValidator())
        self.assertTrue(ctx.validate("11222333000181"))


# Testes do AC8.3 - Validacao de e-mail
class TestValidacaoEmail(unittest.TestCase):
    def test_email_valido_simples(self):
        self.assertTrue(_validar_email("usuario@gmail.com"))

    def test_email_valido_subdominio(self):
        self.assertTrue(_validar_email("user@mail.empresa.com.br"))

    def test_email_sem_arroba(self):
        self.assertFalse(_validar_email("usuariogmail.com"))

    def test_email_sem_dominio(self):
        self.assertFalse(_validar_email("usuario@gmail"))

    def test_email_vazio(self):
        self.assertFalse(_validar_email(""))

    def test_email_dois_arrobas(self):
        self.assertFalse(_validar_email("user@@gmail.com"))


# Testes do AC4.2 - Impedir cadastro de bloco duplicado (usando mock do banco)
class TestBlocoDuplicata(unittest.TestCase):
    @patch('models.bloco.get_connection')
    def test_criar_bloco_novo(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.execute.return_value = None
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Bloco.criar("A")
        self.assertTrue(sucesso)
        self.assertIn("sucesso", msg.lower())

    @patch('models.bloco.get_connection')
    def test_criar_bloco_duplicado(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("1062 Duplicate entry 'A'")
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Bloco.criar("A")
        self.assertFalse(sucesso)
        self.assertIn("identificador", msg.lower())

    @patch('models.bloco.get_connection')
    def test_criar_bloco_identificador_vazio(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_conn.return_value.cursor.return_value = mock_cursor
        mock_cursor.execute.side_effect = Exception("campo nao pode ser vazio")

        sucesso, msg = Bloco.criar("")
        self.assertFalse(sucesso)


# Testes do AC9.5 - Associacao de proprietario a unidade
class TestAssociacaoInvalida(unittest.TestCase):
    @patch('models.proprietario.get_connection')
    def test_associacao_falha_por_erro_no_banco(self, mock_conn):
        from models.proprietario import Proprietario

        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("Foreign key constraint fails")
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Proprietario.associar_unidade(999, 999)
        self.assertFalse(sucesso)
        self.assertEqual(msg, "Não foi possível registrar a associação")

    @patch('models.proprietario.get_connection')
    def test_associacao_bem_sucedida(self, mock_conn):
        from models.proprietario import Proprietario

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = None
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Proprietario.associar_unidade(1, 1)
        self.assertTrue(sucesso)
        self.assertIn("sucesso", msg.lower())


if __name__ == '__main__':
    unittest.main(verbosity=2)
