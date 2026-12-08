from qgis.core import (
    QgsVectorFileWriter,
    QgsCoordinateTransformContext
)


def write_to_gpkg(
    layer,
    gpkg_path,
    layer_name
):

    options = (
        QgsVectorFileWriter.SaveVectorOptions()
    )

    options.driverName = "GPKG"

    options.layerName = layer_name

    QgsVectorFileWriter.writeAsVectorFormatV3(
        layer,
        gpkg_path,
        QgsCoordinateTransformContext(),
        options
    )