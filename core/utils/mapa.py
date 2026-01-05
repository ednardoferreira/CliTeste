import io
import base64
import matplotlib.pyplot as plt
from shapely import wkb
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import transform
from pyproj import Transformer
import contextily as ctx


def gerar_mapa_em_memoria(
    geom_wkb: bytes,
    srid_origem: int,
    cfg_mapa: dict
) -> str:
    """Gera mapa PNG em memória (base64) a partir de geometria WKB."""
    if not geom_wkb:
        return None

    # 1. Carrega geometria
    geom = wkb.loads(geom_wkb)

    # 2. Reprojeta para Web Mercator
    transformer = Transformer.from_crs(f"EPSG:{srid_origem}", "EPSG:3857", always_xy=True)
    geom_3857 = transform(transformer.transform, geom)

    # 3. Cria figura
    fig, ax = plt.subplots(
        figsize=(cfg_mapa.get("largura", 6), cfg_mapa.get("altura", 6)),
        dpi=cfg_mapa.get("dpi", 300)
    )

    # 4. Plota geometria
    def plot_polygon(polygon: Polygon):
        x, y = polygon.exterior.xy
        ax.fill(x, y, facecolor="none", edgecolor="red", linewidth=2)

    if isinstance(geom_3857, Polygon):
        plot_polygon(geom_3857)
    elif isinstance(geom_3857, MultiPolygon):
        for poly in geom_3857.geoms:
            plot_polygon(poly)
    else:
        raise TypeError(f"Tipo de geometria não suportado: {geom_3857.geom_type}")

    # 5. Ajusta limites
    minx, miny, maxx, maxy = geom_3857.bounds
    margem = cfg_mapa.get("margem_metros", 20)
    ax.set_xlim(minx - margem, maxx + margem)
    ax.set_ylim(miny - margem, maxy + margem)

    # 6. Basemap OSM
    ctx.add_basemap(ax, source=ctx.providers.OpenStreetMap.Mapnik, zoom=cfg_mapa.get("zoom_max", 18))

    ax.set_axis_off()

    # 7. Salva em memória
    buffer = io.BytesIO()
    plt.savefig(buffer, format="png", bbox_inches="tight")
    plt.close(fig)
    buffer.seek(0)
    return base64.b64encode(buffer.read()).decode("utf-8")
