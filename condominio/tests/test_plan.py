"""
Testes unitarios do projeto Condominio (Grupo 3)
Divisao por US (sem repetir a dupla que elaborou os ACs):
- US4 (AC4.2, AC4.4): Carla Colletes e Lais Lavoura
- US5 (AC5.2, AC5.5): Victoria Furlan e Larissa Pereira
- US6 (AC6.2): Danielly Vieira e Larissa Pereira
- US7 (AC7.2, AC7.5): Danielly Vieira e Lais Lavoura
- US8 (AC8.2, AC8.3): Victoria Furlan e Larissa Pereira
- US9 (AC9.5): Carla Colletes e Lais Lavoura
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
from routes.proprietarios import _validar_email


def _preparar_cursor(mock_conn):
    # Conecta um cursor falso a conexao simulada e devolve esse cursor
    mock_cursor = MagicMock()
    mock_conn.return_value.cursor.return_value = mock_cursor
    return mock_cursor


# US8 (AC8.2) - Validacao de CPF e CNPJ (Strategy) - Victoria Furlan e Larissa Pereira
class TestValidacaoDocumento(unittest.TestCase):
    def test_cpf(self):
        validator = CPFValidator()
        validos = ["52998224725", "529.982.247-25"]
        invalidos = {
            "digito verificador errado": "52998224726",
            "sequencia repetida": "11111111111",
            "tamanho curto": "1234567",
            "tamanho longo": "529982247251",
            "vazio": "",
            "apenas letras": "abcdefghijk",
        }
        for cpf in validos:
            with self.subTest(valido=cpf):
                self.assertTrue(validator.validate(cpf))
        for caso, cpf in invalidos.items():
            with self.subTest(invalido=caso):
                self.assertFalse(validator.validate(cpf))

    def test_cnpj(self):
        validator = CNPJValidator()
        validos = ["11222333000181", "11.222.333/0001-81"]
        invalidos = {
            "digito verificador errado": "11222333000182",
            "sequencia repetida": "00000000000000",
            "tamanho incorreto": "1122233300018",
            "vazio": "",
        }
        for cnpj in validos:
            with self.subTest(valido=cnpj):
                self.assertTrue(validator.validate(cnpj))
        for caso, cnpj in invalidos.items():
            with self.subTest(invalido=caso):
                self.assertFalse(validator.validate(cnpj))

    def test_contexto_strategy(self):
        ctx = DocumentValidatorContext(CPFValidator())
        self.assertTrue(ctx.validate("529.982.247-25"))
        self.assertFalse(ctx.validate("11222333000181"))

        ctx.set_validator(CNPJValidator())
        self.assertTrue(ctx.validate("11222333000181"))


# US8 (AC8.3) - Validacao de e-mail - Victoria Furlan e Larissa Pereira
class TestValidacaoEmail(unittest.TestCase):
    def test_email(self):
        validos = ["usuario@gmail.com", "user@mail.empresa.com.br"]
        invalidos = {
            "sem arroba": "usuariogmail.com",
            "sem dominio": "usuario@gmail",
            "vazio": "",
            "dois arrobas": "user@@gmail.com",
        }
        for email in validos:
            with self.subTest(valido=email):
                self.assertTrue(_validar_email(email))
        for caso, email in invalidos.items():
            with self.subTest(invalido=caso):
                self.assertFalse(_validar_email(email))

    def test_email_sem_usuario_antes_arroba(self):
        self.assertFalse(_validar_email("@gmail.com"))


# US4 (AC4.2, AC4.4) - Blocos - Carla Colletes e Lais Lavoura
class TestBloco(unittest.TestCase):
    def test_criar_bloco(self):
        from models.bloco import Bloco

        with self.subTest(caso="novo"), patch('models.bloco.get_connection') as mock_conn:
            _preparar_cursor(mock_conn)
            sucesso, msg = Bloco.criar("A")
            self.assertTrue(sucesso)
            self.assertIn("sucesso", msg.lower())

        with self.subTest(caso="duplicado"), patch('models.bloco.get_connection') as mock_conn:
            mock_cursor = _preparar_cursor(mock_conn)
            mock_cursor.execute.side_effect = Exception("1062 Duplicate entry 'A'")
            sucesso, msg = Bloco.criar("A")
            self.assertFalse(sucesso)
            self.assertIn("identificador", msg.lower())

    @patch('models.bloco.get_connection')
    def test_criar_bloco_apenas_espacos(self, mock_conn):
        from models.bloco import Bloco
        _preparar_cursor(mock_conn)

        sucesso, _ = Bloco.criar("   ")
        self.assertFalse(sucesso)

    def test_excluir_bloco(self):
        from models.bloco import Bloco
        # (unidades no bloco, sucesso esperado, trecho da mensagem)
        casos = [
            (2, False, "unidades"),
            (0, True, "sucesso"),
        ]
        for qtd, esperado, trecho in casos:
            with self.subTest(unidades=qtd), patch('models.bloco.get_connection') as mock_conn:
                _preparar_cursor(mock_conn).fetchone.return_value = (qtd,)

                sucesso, msg = Bloco.excluir(1)
                self.assertEqual(sucesso, esperado)
                self.assertIn(trecho, msg.lower())


# US5 (AC5.2, AC5.5) - Visualizar Unidades por Bloco - Victoria Furlan e Larissa Pereira
class TestVisualizarUnidadesBloco(unittest.TestCase):
    def test_listar_unidades_bloco(self):
        from models.bloco import Bloco
        casos = {
            "com dados": [
                {'id': 1, 'numero': '101', 'status': 'ocupado'},
                {'id': 2, 'numero': '102', 'status': 'vago'},
            ],
            "vazio": [],
        }
        for caso, linhas in casos.items():
            with self.subTest(caso=caso), patch('models.bloco.get_connection') as mock_conn:
                _preparar_cursor(mock_conn).fetchall.return_value = linhas

                self.assertEqual(Bloco.listar_unidades(1), linhas)

    def test_rota_ver_unidades_bloco(self):
        from app import app
        client = app.test_client()
        bloco_a = {'id': 1, 'identificador': 'A'}

        with self.subTest(caso="bloco sem unidades"), \
                patch('routes.blocos.Bloco.buscar_por_id', return_value=bloco_a), \
                patch('routes.blocos.Bloco.listar_unidades', return_value=[]), \
                patch('routes.blocos.Bloco.listar', return_value=[bloco_a]):
            resp = client.get('/blocos/1/unidades')
            self.assertEqual(resp.status_code, 200)
            self.assertIn('nenhuma unidade cadastrada', resp.get_data(as_text=True))

        with self.subTest(caso="bloco inexistente"), \
                patch('routes.blocos.Bloco.buscar_por_id', return_value=None):
            resp = client.get('/blocos/999/unidades')
            self.assertEqual(resp.status_code, 302)


# US6 (AC6.2) - Cadastro de Unidades - Danielly Vieira e Larissa Pereira
class TestCadastroUnidade(unittest.TestCase):
    def test_criar_unidade(self):
        from models.unidade import Unidade

        with self.subTest(caso="valida"), patch('models.unidade.get_connection') as mock_conn:
            _preparar_cursor(mock_conn)
            sucesso, msg = Unidade.criar("101", 1)
            self.assertTrue(sucesso)
            self.assertIn("sucesso", msg.lower())

        with self.subTest(caso="duplicada no bloco"), patch('models.unidade.get_connection') as mock_conn:
            mock_cursor = _preparar_cursor(mock_conn)
            mock_cursor.execute.side_effect = Exception("1062 Duplicate entry '101-1'")
            sucesso, msg = Unidade.criar("101", 1)
            self.assertFalse(sucesso)
            self.assertIn("bloco", msg.lower())

    def test_rota_cadastrar_unidade_campo_vazio(self):
        from app import app
        client = app.test_client()
        casos = {
            "sem bloco": {'numero': '101', 'bloco_id': ''},
            "sem numero": {'numero': '', 'bloco_id': '1'},
        }
        for caso, dados in casos.items():
            with self.subTest(caso=caso):
                resp = client.post('/unidades/', data=dados)
                self.assertEqual(resp.status_code, 302)


# US7 (AC7.2, AC7.5) - Consultar unidade por proprietario - Danielly Vieira e Lais Lavoura
class TestConsultaProprietario(unittest.TestCase):
    MARIA = {
        'id': 1, 'nome': 'Maria Silva', 'cpf_cnpj': '52998224725',
        'email': 'maria@gmail.com', 'telefone': '15999990000',
        'unidade_numero': '101', 'bloco_identificador': 'A'
    }

    def test_buscar_proprietario(self):
        from models.proprietario import Proprietario
        casos = [
            ("Maria", [self.MARIA]),
            ("NaoExiste", []),
        ]
        for termo, linhas in casos:
            with self.subTest(termo=termo), patch('models.proprietario.get_connection') as mock_conn:
                _preparar_cursor(mock_conn).fetchall.return_value = linhas

                self.assertEqual(Proprietario.buscar(termo), linhas)

    def test_rota_busca_proprietario(self):
        from app import app
        client = app.test_client()

        with self.subTest(caso="nao encontrado"), \
                patch('routes.proprietarios.Proprietario.buscar', return_value=[]):
            resp = client.get('/proprietarios/busca?termo=Fulano')
            self.assertEqual(resp.status_code, 200)
            self.assertIn('Proprietário não encontrado', resp.get_data(as_text=True))

        outra_unidade = dict(self.MARIA, unidade_numero='202', bloco_identificador='B')
        with self.subTest(caso="agrupa varias unidades"), \
                patch('routes.proprietarios.Proprietario.buscar',
                      return_value=[self.MARIA, outra_unidade]):
            resp = client.get('/proprietarios/busca?termo=Maria')
            html = resp.get_data(as_text=True)
            self.assertEqual(resp.status_code, 200)
            self.assertIn('Unidade 101', html)
            self.assertIn('Unidade 202', html)


# US9 (AC9.5) - Associacao de proprietario a unidade - Carla Colletes e Lais Lavoura
class TestAssociacao(unittest.TestCase):
    def test_associar_unidade(self):
        from models.proprietario import Proprietario

        with self.subTest(caso="erro no banco"), patch('models.proprietario.get_connection') as mock_conn:
            mock_cursor = _preparar_cursor(mock_conn)
            mock_cursor.execute.side_effect = Exception("Foreign key constraint fails")
            sucesso, msg = Proprietario.associar_unidade(999, 999)
            self.assertFalse(sucesso)
            self.assertEqual(msg, "Não foi possível registrar a associação")

        with self.subTest(caso="sucesso"), patch('models.proprietario.get_connection') as mock_conn:
            _preparar_cursor(mock_conn).fetchone.return_value = None
            sucesso, msg = Proprietario.associar_unidade(1, 1)
            self.assertTrue(sucesso)
            self.assertIn("sucesso", msg.lower())

    @patch('routes.proprietarios.Proprietario.buscar_por_id', return_value=None)
    @patch('routes.proprietarios.Unidade.buscar_por_id', return_value={'id': 1, 'numero': '101'})
    def test_rota_associar_dados_invalidos(self, mock_unid, mock_prop):
        from app import app
        client = app.test_client()
        casos = {
            "sem proprietario": {'proprietario_id': '', 'unidade_id': '1'},
            "proprietario inexistente": {'proprietario_id': '999', 'unidade_id': '1'},
        }
        for caso, dados in casos.items():
            with self.subTest(caso=caso):
                resp = client.post('/proprietarios/associar', data=dados)
                self.assertEqual(resp.status_code, 302)


# Exclusao de unidade e proprietario
class TestExclusao(unittest.TestCase):
    def test_excluir_unidade(self):
        from models.unidade import Unidade
        # (proprietarios associados, sucesso esperado, trecho da mensagem)
        casos = [
            (0, True, "sucesso"),
            (1, False, "proprietário"),
        ]
        for qtd, esperado, trecho in casos:
            with self.subTest(proprietarios=qtd), patch('models.unidade.get_connection') as mock_conn:
                _preparar_cursor(mock_conn).fetchone.return_value = (qtd,)

                sucesso, msg = Unidade.excluir(1)
                self.assertEqual(sucesso, esperado)
                self.assertIn(trecho, msg.lower())
                if not esperado:
                    mock_conn.return_value.commit.assert_not_called()

    def test_excluir_proprietario(self):
        from models.proprietario import Proprietario
        # (unidades associadas, sucesso esperado, trecho da mensagem)
        casos = [
            (0, True, "sucesso"),
            (2, False, "unidades"),
        ]
        for qtd, esperado, trecho in casos:
            with self.subTest(unidades=qtd), patch('models.proprietario.get_connection') as mock_conn:
                _preparar_cursor(mock_conn).fetchone.return_value = (qtd,)

                sucesso, msg = Proprietario.excluir(1)
                self.assertEqual(sucesso, esperado)
                self.assertIn(trecho, msg.lower())
                if not esperado:
                    mock_conn.return_value.commit.assert_not_called()


if __name__ == '__main__':
    unittest.main(verbosity=2)
