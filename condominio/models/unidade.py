from models.db import get_connection


class Unidade:
    @staticmethod
    def criar(numero: str, bloco_id: int):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO unidades (numero, bloco_id, status) VALUES (%s, %s, 'vago')",
                (numero, bloco_id)
            )
            conn.commit()
            return True, "Unidade cadastrada com sucesso!"
        except Exception as e:
            if '1062' in str(e) or 'Duplicate' in str(e):
                return False, "Já existe uma unidade com esse número neste bloco."
            return False, f"Erro ao cadastrar unidade: {e}"
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar():
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT u.id, u.numero, u.status, b.identificador AS bloco_identificador
            FROM unidades u
            JOIN blocos b ON u.bloco_id = b.id
            ORDER BY b.identificador, u.numero
        """)
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def buscar_por_id(unidade_id: int):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM unidades WHERE id = %s", (unidade_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def listar_por_bloco(bloco_id: int):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT id, numero, status FROM unidades WHERE bloco_id = %s ORDER BY numero",
            (bloco_id,)
        )
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def excluir(unidade_id: int):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM proprietario_unidade WHERE unidade_id = %s",
                (unidade_id,)
            )
            qtd = cursor.fetchone()[0]
            if qtd > 0:
                return False, "Não é possível excluir a unidade pois ela possui proprietário associado."

            cursor.execute("DELETE FROM unidades WHERE id = %s", (unidade_id,))
            conn.commit()
            return True, "Unidade excluída com sucesso!"
        except Exception as e:
            return False, f"Erro ao excluir unidade: {e}"
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def atualizar_status(unidade_id: int, status: str):
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE unidades SET status = %s WHERE id = %s",
            (status, unidade_id)
        )
        conn.commit()
        cursor.close()
        conn.close()
