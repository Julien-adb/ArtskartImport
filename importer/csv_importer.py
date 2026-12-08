import csv
import re
import tempfile

from pathlib import Path

from qgis.core import (
    QgsProject,
    QgsVectorLayer,
    QgsMarkerSymbol,
    QgsFillSymbol,
    QgsSingleSymbolRenderer,
    QgsPointClusterRenderer
)

# Store Artskart-polygoner kan være svært lange
csv.field_size_limit(1000000000)


def find_geometry_field(fieldnames):
    """
    Finn geometrikolonnen automatisk.
    """

    candidates = [
        "Geometri",
        "geometry",
        "Geometry",
        "geom",
        "wkt",
        "WKT"
    ]

    field_lookup = {
        str(field).lower(): field
        for field in fieldnames
    }

    for candidate in candidates:

        if candidate.lower() in field_lookup:

            return field_lookup[
                candidate.lower()
            ]

    raise Exception(
        "Fant ingen geometri-kolonne i CSV-filen."
    )


def get_geometry_type(wkt):

    if not wkt:
        return None

    wkt = str(wkt).strip().upper()

    match = re.match(
        r"^(?:SRID=\d+;\s*)?([A-Z]+)",
        wkt
    )

    if not match:
        return None

    return match.group(1)


def apply_point_style(layer):

    symbol = QgsMarkerSymbol.createSimple(
        {
            "name": "circle",
            "color": "0,102,204",
            "outline_color": "255,255,255",
            "outline_width": "0.5",
            "size": "3"
        }
    )

    renderer = QgsSingleSymbolRenderer(
        symbol
    )

    layer.setRenderer(
        renderer
    )

    layer.triggerRepaint()


def enable_cluster(layer):

    feature_count = layer.featureCount()

    #
    # Cluster bare store datasett
    #
    if feature_count < 5000:
        return

    renderer = QgsPointClusterRenderer()

    renderer.setEmbeddedRenderer(
        layer.renderer().clone()
    )

    layer.setRenderer(
        renderer
    )

    layer.triggerRepaint()


def apply_polygon_style(layer):

    symbol = QgsFillSymbol.createSimple(
        {
            "color": "255,165,0,40",
            "outline_color": "255,102,0",
            "outline_width": "0.7"
        }
    )

    renderer = QgsSingleSymbolRenderer(
        symbol
    )

    layer.setRenderer(
        renderer
    )

    layer.triggerRepaint()


def create_layer(
    rows,
    fieldnames,
    geometry_field,
    layer_name
):

    if len(rows) == 0:
        return None

    temp_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".csv",
        mode="w",
        newline="",
        encoding="utf-8-sig"
    )

    with temp_file as f:

        writer = csv.DictWriter(
            f,
            fieldnames=fieldnames,
            delimiter=";"
        )

        writer.writeheader()

        writer.writerows(
            rows
        )

    csv_path = temp_file.name.replace(
        "\\",
        "/"
    )

    uri = (
        f"file:///{csv_path}"
        f"?delimiter=;"
        f"&wktField={geometry_field}"
        "&crs=EPSG:25833"
    )

    layer = QgsVectorLayer(
        uri,
        layer_name,
        "delimitedtext"
    )

    if not layer.isValid():

        raise Exception(
            f"Kunne ikke laste lag '{layer_name}'."
        )

    QgsProject.instance().addMapLayer(
        layer
    )

    return layer


def import_artskart_csv(
    csv_path
):

    point_rows = []
    polygon_rows = []
    unknown_rows = []

    total = 0

    with open(
        csv_path,
        "r",
        encoding="utf-8-sig"
    ) as f:

        reader = csv.DictReader(
            f,
            delimiter=";"
        )

        fieldnames = reader.fieldnames

        if not fieldnames:
            raise Exception(
                "CSV-filen mangler kolonneoverskrifter."
            )

        geometry_field = (
            find_geometry_field(
                fieldnames
            )
        )

        for row in reader:

            total += 1

            geometry = row.get(
                geometry_field
            )

            geometry_type = (
                get_geometry_type(
                    geometry
                )
            )

            if geometry_type in (
                "POINT",
                "MULTIPOINT"
            ):

                point_rows.append(
                    row
                )

            elif geometry_type in (
                "POLYGON",
                "MULTIPOLYGON"
            ):

                polygon_rows.append(
                    row
                )

            else:

                unknown_rows.append(
                    row
                )

    #
    # Bruk filnavnet som basis
    #

    basename = Path(
        csv_path
    ).stem

    point_layer_name = (
        f"{basename}_Punkt"
    )

    polygon_layer_name = (
        f"{basename}_Flater"
    )

    #
    # Opprett lag
    #

    point_layer = create_layer(
        point_rows,
        fieldnames,
        geometry_field,
        point_layer_name
    )

    polygon_layer = create_layer(
        polygon_rows,
        fieldnames,
        geometry_field,
        polygon_layer_name
    )

    #
    # Styling
    #

    if point_layer:

        apply_point_style(
            point_layer
        )

        enable_cluster(
            point_layer
        )

    if polygon_layer:

        apply_polygon_style(
            polygon_layer
        )

    #
    # Statistikk
    #

    loaded = 0

    if point_layer:
        loaded += (
            point_layer.featureCount()
        )

    if polygon_layer:
        loaded += (
            polygon_layer.featureCount()
        )

    return {

        "total":
            total,

        "points":
            len(point_rows),

        "polygons":
            len(polygon_rows),

        "unknown":
            len(unknown_rows),

        "loaded":
            loaded,

        "point_layer":
            point_layer,

        "polygon_layer":
            polygon_layer,

        "point_layer_name":
            point_layer_name,

        "polygon_layer_name":
            polygon_layer_name

    }