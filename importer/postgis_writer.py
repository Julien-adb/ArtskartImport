from qgis.core import (
    QgsSettings,
    QgsVectorFileWriter,
    QgsCoordinateTransformContext
)


def get_connection_settings(
    connection_name
):
    """
    Leser en lagret QGIS PostGIS connection.
    """

    settings = QgsSettings()

    settings.beginGroup(
        f"PostgreSQL/connections/{connection_name}"
    )

    connection = {

        "host":
            settings.value(
                "host",
                ""
            ),

        "port":
            settings.value(
                "port",
                "5432"
            ),

        "database":
            settings.value(
                "database",
                ""
            ),

        "username":
            settings.value(
                "username",
                ""
            ),

        "schema":
            settings.value(
                "schema",
                "public"
            )

    }

    settings.endGroup()

    return connection


def write_layer(
    layer,
    connection_name,
    table_name,
    schema="public"
):
    """
    Skriver ett QGIS-lag til PostGIS.
    """

    connection = (
        get_connection_settings(
            connection_name
        )
    )

    options = (
        QgsVectorFileWriter.
        SaveVectorOptions()
    )

    options.actionOnExistingFile = (
        QgsVectorFileWriter.
        ActionOnExistingFile.
        CreateOrOverwriteLayer
    )

    options.layerName = table_name

    options.driverName = (
        "PostgreSQL"
    )

    uri = (
        f"dbname='{connection['database']}' "
        f"host={connection['host']} "
        f"port={connection['port']} "
        f"user={connection['username']} "
        f"active_schema={schema}"
    )

    result = (
        QgsVectorFileWriter.
        writeAsVectorFormatV3(
            layer,
            uri,
            QgsCoordinateTransformContext(),
            options
        )
    )

    return result


def write_postgis(
    point_layer,
    polygon_layer,
    connection_name,
    base_name
):
    """
    Skriver begge lag til PostGIS.
    """

    results = []

    if point_layer:

        results.append(

            write_layer(

                point_layer,

                connection_name,

                f"{base_name.lower()}_punkt"

            )
        )

    if polygon_layer:

        results.append(

            write_layer(

                polygon_layer,

                connection_name,

                f"{base_name.lower()}_flater"

            )
        )

    return results