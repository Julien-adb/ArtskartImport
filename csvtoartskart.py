from pathlib import Path
from collections.abc import Callable

from qgis.core import QgsSettings
from qgis.gui import QgisInterface

from qgis.PyQt.QtCore import (
    QCoreApplication,
    QLocale,
    QTranslator
)

from qgis.PyQt.QtGui import QIcon

from qgis.PyQt.QtWidgets import (
    QAction,
    QMessageBox
)

from .csvtoartskart_dialog import (
    CSVtoArtskartDialog
)


class CSVtoArtskart:

    def __init__(
        self,
        iface: QgisInterface
    ):

        self.iface = iface

        self.plugin_dir = Path(
            __file__
        ).parent

        locale = str(
            QgsSettings().value(
                "locale/userLocale",
                QLocale().name()
            )
        )[0:2]

        locale_path = (
            self.plugin_dir
            / "i18n"
            / f"{locale}.qm"
        )

        if locale_path.exists():

            self.translator = QTranslator()

            self.translator.load(
                str(locale_path)
            )

            QCoreApplication.installTranslator(
                self.translator
            )

        self.actions = []

        self.menu = self.tr(
            "&Artsdatabanken"
        )

    def tr(
        self,
        message
    ):

        return QCoreApplication.translate(
            "CSVtoArtskart",
            message
        )

    def add_action(
        self,
        icon_path,
        text,
        callback,
        enabled_flag=True,
        add_to_menu=True,
        add_to_toolbar=True,
        parent=None
    ):

        icon = QIcon(
            icon_path
        )

        action = QAction(
            icon,
            text,
            parent
        )

        action.triggered.connect(
            callback
        )

        action.setEnabled(
            enabled_flag
        )

        if add_to_toolbar:

            self.iface.addToolBarIcon(
                action
            )

        if add_to_menu:

            self.iface.addPluginToMenu(
                self.menu,
                action
            )

        self.actions.append(
            action
        )

        return action

    def initGui(self):

        icon_path = str(
            self.plugin_dir /
            "icon.png"
        )

        self.add_action(
            icon_path,
            text=self.tr(
                "Import Artskart 3 CSV"
            ),
            callback=self.run,
            parent=self.iface.mainWindow()
        )

    def unload(self):

        for action in self.actions:

            self.iface.removePluginMenu(
                self.menu,
                action
            )

            self.iface.removeToolBarIcon(
                action
            )

    def run(self):

        dlg = CSVtoArtskartDialog(
            self.iface.mainWindow()
        )

        result = dlg.exec()

        if not result:
            return

        values = dlg.get_values()

        if not values["csv_path"]:

            QMessageBox.warning(
                self.iface.mainWindow(),
                "Artskart Import",
                "Velg en Artskart CSV-fil."
            )

            return

        try:

            from .importer.csv_importer import (
                import_artskart_csv
            )

            import_result = (
                import_artskart_csv(
                    csv_path=values[
                        "csv_path"
                    ],

                    layer_name=values[
                        "layer_name"
                    ],

                    load_points=values[
                        "load_points"
                    ],

                    load_polygons=values[
                        "load_polygons"
                    ],

                    enable_cluster=values[
                        "enable_cluster"
                    ]
                )
            )

            #
            # GeoPackage
            #

            if values["storage"] == "gpkg":

                QMessageBox.information(
                    self.iface.mainWindow(),
                    "GeoPackage",
                    (
                        "GeoPackage-støtte "
                        "kommer i neste versjon.\n\n"
                        f"Valgt fil:\n"
                        f"{values['gpkg_path']}"
                    )
                )

            #
            # PostGIS
            #

            elif values["storage"] == "postgis":

                QMessageBox.information(
                    self.iface.mainWindow(),
                    "PostGIS",
                    (
                        "PostGIS-støtte "
                        "kommer i neste versjon.\n\n"
                        f"Tilkobling:\n"
                        f"{values['connection']}"
                    )
                )

            #
            # Åpne attributtabell
            #

            if values[
                "open_attribute_table"
            ]:

                if import_result[
                    "point_layer"
                ]:

                    self.iface.showAttributeTable(
                        import_result[
                            "point_layer"
                        ]
                    )

                elif import_result[
                    "polygon_layer"
                ]:

                    self.iface.showAttributeTable(
                        import_result[
                            "polygon_layer"
                        ]
                    )

            #
            # Statistikk
            #

            csv_name = Path(
                values["csv_path"]
            ).name

            msg = (

                f"Import fullført\n\n"

                f"CSV-fil:\n"
                f"{csv_name}\n\n"

                f"Punktlag:\n"
                f"{import_result['point_layer_name']}\n\n"

                f"Flatelag:\n"
                f"{import_result['polygon_layer_name']}\n\n"

                f"Totalt antall objekter:\n"
                f"{import_result['total']}\n\n"

                f"Punkt:\n"
                f"{import_result['points']}\n\n"

                f"Flater:\n"
                f"{import_result['polygons']}\n\n"

                f"Ukjente:\n"
                f"{import_result['unknown']}\n\n"

                f"Lastet inn:\n"
                f"{import_result['loaded']}"
            )

            if values["storage"] == "gpkg":

                msg += (
                    f"\n\nGeoPackage:\n"
                    f"{values['gpkg_path']}"
                )

            if values["storage"] == "postgis":

                msg += (
                    f"\n\nPostGIS connection:\n"
                    f"{values['connection']}"
                )

            QMessageBox.information(
                self.iface.mainWindow(),
                "Artskart Import",
                msg
            )

        except Exception as ex:

            QMessageBox.critical(
                self.iface.mainWindow(),
                "Artskart Import feilet",
                str(ex)
            )