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
    QWidget,
    QFileDialog,
    QMessageBox
)


class CSVtoArtskart:
    """QGIS Plugin Implementation."""

    def __init__(self, iface: QgisInterface):

        self.iface = iface
        self.plugin_dir = Path(__file__).parent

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

    def tr(self, message):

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
        status_tip=None,
        whats_this=None,
        parent=None,
    ):

        icon = QIcon(icon_path)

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

        if status_tip:
            action.setStatusTip(
                status_tip
            )

        if whats_this:
            action.setWhatsThis(
                whats_this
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
            Path(__file__).parent
            / "icon.png"
        )

        self.add_action(
            icon_path,
            text=self.tr(
                "Import Artskart CSV"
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

        csv_path, _ = QFileDialog.getOpenFileName(
            self.iface.mainWindow(),
            "Velg Artskart CSV-fil",
            "",
            "CSV (*.csv)"
        )

        if not csv_path:
            return

        try:

            from .importer.csv_importer import (
                import_artskart_csv
            )

            result = import_artskart_csv(
                csv_path
            )

            QMessageBox.information(
                self.iface.mainWindow(),
                "Artskart import",
                (
                    f"Import fullført\n\n"
                    f"Totalt: {result['total']}\n"
                    f"Punkt: {result['points']}\n"
                    f"Flater: {result['polygons']}\n"
                    f"Ukjente: {result['unknown']}\n"
                    f"Lastet inn: {result['loaded']}"
                )
            )

        except Exception as ex:

            QMessageBox.critical(
                self.iface.mainWindow(),
                "Artskart Import",
                str(ex)
            )