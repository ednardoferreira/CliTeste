from core.repositories.base_repository import BaseRepository

class LoteRepository(BaseRepository):

    def buscar_fortaleza_lote_basico(self, numero_lote):
        sql = """
        select 
        id,uso_solo
        from mvp."lotes_Fortaleza"
        WHERE id = %s
        """

        return self.fetch_one(sql, (numero_lote,))

    def buscar_fortaleza_lote_cheio(self, numero_lote):
        sql = """
        SELECT
            id,uso_solo,area_edif_,cartografi
            from mvp."lotes_Fortaleza"
        WHERE id = %s
        """

        return self.fetch_one(sql, (numero_lote,))
