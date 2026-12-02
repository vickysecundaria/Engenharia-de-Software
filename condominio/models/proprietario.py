from models.db import get_connection
from models.pessoa import Pessoa


class Proprietario(Pessoa):
    def __init__(self, nome: str, cpf_cnpj: str, email: str, telefone: str):
        self._nome = nome
        self._cpf_cnpj = cpf_cnpj
        self._email = email
        self._telefone = telefone

    def get_nome(self) -> str:
        return self._nome

    def get_documento(self) -> str:
        return self._cpf_cnpj

    def get_email(self) -> str:
        return self._email

    def get_telefone(self) -> str:
        return self._telefone

    @staticmethod
    def criar(nome: str, cpf_cnpj: str, email: str, telefone: str):
        proprietario = Proprietario(nome, cpf_cnpj, email, telefone)
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO proprietarios (nome, cpf_cnpj, email, telefone) VALUES (%s, %s, %s, %s)",
                (
                    proprietario.get_nome(),
                    proprietario.get_documento(),
                    proprietario.get_email(),
                    proprietario.get_telefone()
                )
            )
            conn.commit()
            return True, "Proprietário cadastrado com sucesso!"
        except Exception as e:
            if '1062' in str(e) or 'Duplicate' in str(e):
                return False, "Já existe um proprietário cadastrado com esse CPF/CNPJ."
            return False, f"Erro ao cadastrar proprietário: {e}"
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar():
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM proprietarios ORDER BY nome")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def buscar_por_id(proprietario_id: int):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM proprietarios WHERE id = %s", (proprietario_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def buscar(termo: str):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.id, p.nome, p.cpf_cnpj, p.email, p.telefone,
                   u.numero AS unidade_numero, b.identificador AS bloco_identificador
            FROM proprietarios p
            LEFT JOIN proprietario_unidade pu ON p.id = pu.proprietario_id
            LEFT JOIN unidades u ON pu.unidade_id = u.id
            LEFT JOIN blocos b ON u.bloco_id = b.id
            WHERE p.nome LIKE %s OR p.cpf_cnpj LIKE %s
            ORDER BY p.nome
        """, (f'%{termo}%', f'%{termo}%'))
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def excluir(proprietario_id: int):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM proprietario_unidade WHERE proprietario_id = %s",
                (proprietario_id,)
            )
            qtd = cursor.fetchone()[0]
            if qtd > 0:
                return False, "Não é possível excluir o proprietário pois ele possui unidades associadas."

            cursor.execute("DELETE FROM proprietarios WHERE id = %s", (proprietario_id,))
            conn.commit()
            return True, "Proprietário excluído com sucesso!"
        except Exception as e:
            return False, f"Erro ao excluir proprietário: {e}"
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def associar_unidade(proprietario_id: int, unidade_id: int):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT id FROM proprietario_unidade WHERE unidade_id = %s",
                (unidade_id,)
            )
            existente = cursor.fetchone()

            if existente:
                cursor.execute(
                    "UPDATE proprietario_unidade SET proprietario_id = %s WHERE unidade_id = %s",
                    (proprietario_id, unidade_id)
                )
            else:
                cursor.execute(
                    "INSERT INTO proprietario_unidade (proprietario_id, unidade_id) VALUES (%s, %s)",
                    (proprietario_id, unidade_id)
                )

            cursor.execute(
                "UPDATE unidades SET status = 'ocupado' WHERE id = %s",
                (unidade_id,)
            )
            conn.commit()
            return True, "Associação realizada com sucesso!"
        except Exception:
            return False, "Não foi possível registrar a associação"
        finally:
            cursor.close()
            conn.close()
