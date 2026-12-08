import json
import sqlite3


class DatabaseCRUD:
    def __init__(self, database: str, table: str):
        self._database = database
        self._table = table
        self._connection = None

    def connect(self):
        self._connection = sqlite3.connect(self._database)
        self._connection.row_factory = sqlite3.Row
        self._criar_tabela()

    def disconnect(self):
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    def create(self, data: dict):
        self._verificar_conexao()
        cursor = self._connection.execute(
            f"INSERT INTO {self._table} (data) VALUES (?)",
            (json.dumps(data),)
        )
        self._connection.commit()
        return cursor.lastrowid

    def read(self, record_id: int):
        self._verificar_conexao()
        cursor = self._connection.execute(
            f"SELECT id, data FROM {self._table} WHERE id = ?",
            (record_id,)
        )
        linha = cursor.fetchone()
        if linha is None:
            return None
        return self._formatar_registro(linha)

    def read_all(self):
        self._verificar_conexao()
        cursor = self._connection.execute(
            f"SELECT id, data FROM {self._table}"
        )
        registros = []
        for linha in cursor.fetchall():
            registros.append(self._formatar_registro(linha))
        return registros

    def update(self, record_id: int, data: dict):
        self._verificar_conexao()
        if not self.exists(record_id):
            return False
        self._connection.execute(
            f"UPDATE {self._table} SET data = ? WHERE id = ?",
            (json.dumps(data), record_id)
        )
        self._connection.commit()
        return True

    def delete(self, record_id: int):
        self._verificar_conexao()
        if not self.exists(record_id):
            return False
        self._connection.execute(
            f"DELETE FROM {self._table} WHERE id = ?",
            (record_id,)
        )
        self._connection.commit()
        return True

    def find(self, filters: dict):
        self._verificar_conexao()
        resultados = []
        for registro in self.read_all():
            encontrou = True
            for chave, valor in filters.items():
                if registro.get(chave) != valor:
                    encontrou = False
                    break
            if encontrou:
                resultados.append(registro)
        return resultados

    def count(self):
        self._verificar_conexao()
        cursor = self._connection.execute(
            f"SELECT COUNT(*) FROM {self._table}"
        )
        return cursor.fetchone()[0]

    def exists(self, record_id: int):
        self._verificar_conexao()
        cursor = self._connection.execute(
            f"SELECT id FROM {self._table} WHERE id = ?",
            (record_id,)
        )
        return cursor.fetchone() is not None

    def create_many(self, records: list):
        self._verificar_conexao()
        ids = []
        for data in records:
            cursor = self._connection.execute(
                f"INSERT INTO {self._table} (data) VALUES (?)",
                (json.dumps(data),)
            )
            ids.append(cursor.lastrowid)
        self._connection.commit()
        return ids

    def delete_all(self):
        self._verificar_conexao()
        total = self.count()
        self._connection.execute(f"DELETE FROM {self._table}")
        self._connection.commit()
        return total

    def _criar_tabela(self):
        self._connection.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {self._table} (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data TEXT NOT NULL
            )
            """
        )
        self._connection.commit()

    def _verificar_conexao(self):
        if self._connection is None:
            self.connect()

    def _formatar_registro(self, linha):
        registro = json.loads(linha["data"])
        registro["id"] = linha["id"]
        return registro
