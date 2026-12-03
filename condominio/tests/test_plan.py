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


def _validar_email(email: str) -> bool:
    partes = email.split('@')
    if len(partes) != 2:
        return False
    return '.' in partes[1] and len(partes[1]) > 2


# US8 (AC8.2) - Validacao de CPF (Strategy) - Victoria Furlan e Larissa Pereira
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


# US8 (AC8.2) - Validacao de CNPJ (Strategy) - Victoria Furlan e Larissa Pereira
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


# US8 (AC8.2) - Contexto Strategy - Victoria Furlan e Larissa Pereira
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


# US8 (AC8.3) - Validacao de e-mail - Victoria Furlan e Larissa Pereira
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

    def test_email_sem_usuario_antes_arroba(self):
        self.assertFalse(_validar_email("@gmail.com"))


# US4 (AC4.2, AC4.4) - Blocos - Carla Colletes e Lais Lavoura
class TestBloco(unittest.TestCase):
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
    def test_criar_bloco_apenas_espacos(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.execute.return_value = None
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, _ = Bloco.criar("   ")
        self.assertFalse(sucesso)

    @patch('models.bloco.get_connection')
    def test_excluir_bloco_com_unidades(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (2,)
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Bloco.excluir(1)
        self.assertFalse(sucesso)
        self.assertIn("unidades", msg.lower())

    @patch('models.bloco.get_connection')
    def test_excluir_bloco_sem_unidades(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (0,)
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Bloco.excluir(1)
        self.assertTrue(sucesso)
        self.assertIn("sucesso", msg.lower())


# US5 (AC5.2, AC5.5) - Visualizar Unidades por Bloco - Victoria Furlan e Larissa Pereira
class TestVisualizarUnidadesBloco(unittest.TestCase):
    @patch('models.bloco.get_connection')
    def test_listar_unidades_bloco_com_dados(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [
            {'id': 1, 'numero': '101', 'status': 'ocupado'},
            {'id': 2, 'numero': '102', 'status': 'vago'},
        ]
        mock_conn.return_value.cursor.return_value = mock_cursor

        unidades = Bloco.listar_unidades(1)
        self.assertEqual(len(unidades), 2)
        self.assertEqual(unidades[0]['status'], 'ocupado')

    @patch('models.bloco.get_connection')
    def test_listar_unidades_bloco_vazio(self, mock_conn):
        from models.bloco import Bloco

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        mock_conn.return_value.cursor.return_value = mock_cursor

        unidades = Bloco.listar_unidades(1)
        self.assertEqual(unidades, [])

    @patch('routes.blocos.Bloco.buscar_por_id', return_value={'id': 1, 'identificador': 'A'})
    @patch('routes.blocos.Bloco.listar_unidades', return_value=[])
    @patch('routes.blocos.Bloco.listar', return_value=[{'id': 1, 'identificador': 'A'}])
    def test_rota_ver_unidades_bloco_vazio(self, mock_listar, mock_unid, mock_buscar):
        from app import app
        client = app.test_client()
        resp = client.get('/blocos/1/unidades')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('nenhuma unidade cadastrada', resp.get_data(as_text=True))

    @patch('routes.blocos.Bloco.buscar_por_id', return_value=None)
    def test_rota_ver_unidades_bloco_inexistente(self, mock_buscar):
        from app import app
        client = app.test_client()
        resp = client.get('/blocos/999/unidades')
        self.assertEqual(resp.status_code, 302)


# US6 (AC6.2) - Cadastro de Unidades - Danielly Vieira e Larissa Pereira
class TestCadastroUnidade(unittest.TestCase):
    @patch('models.unidade.get_connection')
    def test_criar_unidade_valida(self, mock_conn):
        from models.unidade import Unidade

        mock_cursor = MagicMock()
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Unidade.criar("101", 1)
        self.assertTrue(sucesso)
        self.assertIn("sucesso", msg.lower())

    @patch('models.unidade.get_connection')
    def test_criar_unidade_duplicada_no_bloco(self, mock_conn):
        from models.unidade import Unidade

        mock_cursor = MagicMock()
        mock_cursor.execute.side_effect = Exception("1062 Duplicate entry '101-1'")
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Unidade.criar("101", 1)
        self.assertFalse(sucesso)
        self.assertIn("bloco", msg.lower())

    def test_rota_cadastrar_unidade_sem_bloco(self):
        from app import app
        client = app.test_client()
        resp = client.post('/unidades/', data={'numero': '101', 'bloco_id': ''})
        self.assertEqual(resp.status_code, 302)

    def test_rota_cadastrar_unidade_sem_numero(self):
        from app import app
        client = app.test_client()
        resp = client.post('/unidades/', data={'numero': '', 'bloco_id': '1'})
        self.assertEqual(resp.status_code, 302)


# US7 (AC7.2, AC7.5) - Consultar unidade por proprietario - Danielly Vieira e Lais Lavoura
class TestConsultaProprietario(unittest.TestCase):
    @patch('models.proprietario.get_connection')
    def test_buscar_proprietario_por_nome(self, mock_conn):
        from models.proprietario import Proprietario

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = [{
            'id': 1, 'nome': 'Maria Silva', 'cpf_cnpj': '52998224725',
            'email': 'maria@gmail.com', 'telefone': '15999990000',
            'unidade_numero': '101', 'bloco_identificador': 'A'
        }]
        mock_conn.return_value.cursor.return_value = mock_cursor

        res = Proprietario.buscar("Maria")
        self.assertEqual(len(res), 1)
        self.assertEqual(res[0]['unidade_numero'], '101')

    @patch('models.proprietario.get_connection')
    def test_buscar_proprietario_inexistente(self, mock_conn):
        from models.proprietario import Proprietario

        mock_cursor = MagicMock()
        mock_cursor.fetchall.return_value = []
        mock_conn.return_value.cursor.return_value = mock_cursor

        res = Proprietario.buscar("NaoExiste")
        self.assertEqual(res, [])

    @patch('routes.proprietarios.Proprietario.buscar', return_value=[])
    def test_rota_busca_proprietario_nao_encontrado(self, mock_buscar):
        from app import app
        client = app.test_client()
        resp = client.get('/proprietarios/busca?termo=Fulano')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('Proprietário não encontrado', resp.get_data(as_text=True))

    @patch('routes.proprietarios.Proprietario.buscar', return_value=[
        {
            'id': 1, 'nome': 'Maria Silva', 'cpf_cnpj': '52998224725',
            'email': 'maria@gmail.com', 'telefone': '15999990000',
            'unidade_numero': '101', 'bloco_identificador': 'A'
        },
        {
            'id': 1, 'nome': 'Maria Silva', 'cpf_cnpj': '52998224725',
            'email': 'maria@gmail.com', 'telefone': '15999990000',
            'unidade_numero': '202', 'bloco_identificador': 'B'
        }
    ])
    def test_rota_busca_agrupa_varias_unidades(self, mock_buscar):
        from app import app
        client = app.test_client()
        resp = client.get('/proprietarios/busca?termo=Maria')
        html = resp.get_data(as_text=True)
        self.assertEqual(resp.status_code, 200)
        self.assertIn('Unidade 101', html)
        self.assertIn('Unidade 202', html)


# US9 (AC9.5) - Associacao de proprietario a unidade - Carla Colletes e Lais Lavoura
class TestAssociacao(unittest.TestCase):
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

    def test_rota_associar_sem_proprietario(self):
        from app import app
        client = app.test_client()
        resp = client.post('/proprietarios/associar', data={'proprietario_id': '', 'unidade_id': '1'})
        self.assertEqual(resp.status_code, 302)

    @patch('routes.proprietarios.Proprietario.buscar_por_id', return_value=None)
    @patch('routes.proprietarios.Unidade.buscar_por_id', return_value={'id': 1, 'numero': '101'})
    def test_rota_associar_proprietario_inexistente(self, mock_unid, mock_prop):
        from app import app
        client = app.test_client()
        resp = client.post(
            '/proprietarios/associar',
            data={'proprietario_id': '999', 'unidade_id': '1'},
            follow_redirects=False
        )
        self.assertEqual(resp.status_code, 302)


# Exclusao de unidade e proprietario
class TestExclusao(unittest.TestCase):
    @patch('models.unidade.get_connection')
    def test_excluir_unidade_sem_proprietario(self, mock_conn):
        from models.unidade import Unidade

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (0,)
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Unidade.excluir(1)
        self.assertTrue(sucesso)
        self.assertIn("sucesso", msg.lower())

    @patch('models.unidade.get_connection')
    def test_excluir_unidade_com_proprietario(self, mock_conn):
        from models.unidade import Unidade

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (1,)
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Unidade.excluir(1)
        self.assertFalse(sucesso)
        self.assertIn("proprietário", msg.lower())
        mock_conn.return_value.commit.assert_not_called()

    @patch('models.proprietario.get_connection')
    def test_excluir_proprietario_sem_unidades(self, mock_conn):
        from models.proprietario import Proprietario

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (0,)
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Proprietario.excluir(1)
        self.assertTrue(sucesso)
        self.assertIn("sucesso", msg.lower())

    @patch('models.proprietario.get_connection')
    def test_excluir_proprietario_com_unidades(self, mock_conn):
        from models.proprietario import Proprietario

        mock_cursor = MagicMock()
        mock_cursor.fetchone.return_value = (2,)
        mock_conn.return_value.cursor.return_value = mock_cursor

        sucesso, msg = Proprietario.excluir(1)
        self.assertFalse(sucesso)
        self.assertIn("unidades", msg.lower())
        mock_conn.return_value.commit.assert_not_called()

    @patch('routes.unidades.Unidade.excluir', return_value=(True, "Unidade excluída com sucesso!"))
    def test_rota_excluir_unidade(self, mock_excluir):
        from app import app
        client = app.test_client()
        resp = client.post('/unidades/excluir/1')
        self.assertEqual(resp.status_code, 302)
        mock_excluir.assert_called_once_with(1)

    @patch('routes.proprietarios.Proprietario.excluir', return_value=(True, "Proprietário excluído com sucesso!"))
    def test_rota_excluir_proprietario(self, mock_excluir):
        from app import app
        client = app.test_client()
        resp = client.post('/proprietarios/excluir/1')
        self.assertEqual(resp.status_code, 302)
        mock_excluir.assert_called_once_with(1)


if __name__ == '__main__':
    unittest.main(verbosity=2)
