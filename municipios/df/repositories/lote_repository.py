from core.repositories.base_repository import BaseRepository


class LoteRepository(BaseRepository):

    def buscar_por_id(self, numero_lote):
        sql = """
        SELECT
            id AS numero_lote,
            pu_end_car AS endereco,
            x AS coordenada_x,
            y AS coordenada_y,
            pn_norma_a AS norma,
            pu_ra AS ra,
            ST_AsEWKB(geom) AS geom,
            ST_SRID(geom) AS srid
        FROM mvp."lotes_DF"
        WHERE id = %s
        """
        return self.fetch_one(sql, (numero_lote,))