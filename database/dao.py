from database.DB_connect import DBConnect
from model.magazzino import Magazzino
from model.rotta import Rotta


class DAO:
    """
    Implementare tutte le funzioni necessarie a interrogare il database.
    """

    @staticmethod
    def get_all_magazzini() -> list[Magazzino]:
        conn = DBConnect.get_connection()
        result = []
        if conn is None:
            print("Errore di connessione al database.")
            return result

        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT id, nome, citta, superficie, capienza, attivo
            FROM magazzino
        """
        cursor.execute(query)

        for row in cursor:
            result.append(
                Magazzino(
                    id=row["id"],
                    nome=row["nome"],
                    citta=row["citta"],
                    superficie=row["superficie"],
                    capienza=row["capienza"],
                    attivo=bool(row["attivo"])
                )
            )

        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_rotte_fino_anno(anno: int) -> list[Rotta]:
        conn = DBConnect.get_connection()
        result = []
        if conn is None:
            print("Errore di connessione al database.")
            return result

        cursor = conn.cursor(dictionary=True)
        query = """
            SELECT id, id_magazzino1, id_magazzino2, distanza, tipo_strada, durata, anno
            FROM rotta
            WHERE anno <= %s
        """
        cursor.execute(query, (anno,))

        for row in cursor:
            result.append(
                Rotta(
                    id=row["id"],
                    id_magazzino1=row["id_magazzino1"],
                    id_magazzino2=row["id_magazzino2"],
                    distanza=float(row["distanza"]),
                    tipo_strada=row["tipo_strada"],
                    durata=row["durata"],
                    anno=row["anno"]
                )
            )

        cursor.close()
        conn.close()
        return result
