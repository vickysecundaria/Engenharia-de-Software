from models.db import get_connection


class Bloco:
    @staticmethod
    def criar(identificador: str):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO blocos (identificador) VALUES (%s)",
                (identificador,)
            )
            conn.commit()
            return True, "Bloco cadastrado com sucesso!"
        except Exception as e:
            if '1062' in str(e) or 'Duplicate' in str(e):
                return False, "Já existe um bloco com esse identificador."
            return False, f"Erro ao cadastrar bloco: {e}"
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar():
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM blocos ORDER BY identificador")
        result = cursor.fetchall()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def buscar_por_id(bloco_id: int):
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM blocos WHERE id = %s", (bloco_id,))
        result = cursor.fetchone()
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def excluir(bloco_id: int):
        conn = get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "SELECT COUNT(*) FROM unidades WHERE bloco_id = %s",
                (bloco_id,)
            )
            qtd = cursor.fetchone()[0]
            if qtd > 0:
                return False, "Não é possível excluir o bloco pois ele possui unidades associadas."

            cursor.execute("DELETE FROM blocos WHERE id = %s", (bloco_id,))
            conn.commit()
            return True, "Bloco excluído com sucesso!"
        except Exception as e:
            return False, f"Erro ao excluir bloco: {e}"
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def listar_unidades(bloco_id: int):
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
