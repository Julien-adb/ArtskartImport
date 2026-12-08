from qgis.core import QgsSettings

from qgis.PyQt.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QFileDialog,
    QRadioButton,
    QGroupBox,
    QCheckBox,
    QComboBox,
    QDialogButtonBox
)


class CSVtoArtskartDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle(
            "Artskart 3 Import"
        )

        self.resize(700, 520)

        layout = QVBoxLayout(self)

        #
        # CSV
        #

        csv_group = QGroupBox(
            "Artskart CSV-fil"
        )

        csv_layout = QHBoxLayout()

        self.csv_path = QLineEdit()

        btn_csv = QPushButton(
            "Velg CSV..."
        )

        btn_csv.clicked.connect(
            self.select_csv
        )

        csv_layout.addWidget(
            self.csv_path
        )

        csv_layout.addWidget(
            btn_csv
        )

        csv_group.setLayout(
            csv_layout
        )

        layout.addWidget(
            csv_group
        )

        #
        # Lagnavn
        #

        name_group = QGroupBox(
            "Lagnavn"
        )

        name_layout = QHBoxLayout()

        self.layer_name = QLineEdit()

        self.layer_name.setPlaceholderText(
            "Eksempel: Bever"
        )

        name_layout.addWidget(
            QLabel("Navn:")
        )

        name_layout.addWidget(
            self.layer_name
        )

        name_group.setLayout(
            name_layout
        )

        layout.addWidget(
            name_group
        )

        #
        # Datasett
        #

        data_group = QGroupBox(
            "Importer"
        )

        data_layout = QVBoxLayout()

        self.load_points = QCheckBox(
            "Importer punkt"
        )

        self.load_points.setChecked(
            True
        )

        self.load_polygons = QCheckBox(
            "Importer flater"
        )

        self.load_polygons.setChecked(
            True
        )

        data_layout.addWidget(
            self.load_points
        )

        data_layout.addWidget(
            self.load_polygons
        )

        data_group.setLayout(
            data_layout
        )

        layout.addWidget(
            data_group
        )

        #
        # Visning
        #

        view_group = QGroupBox(
            "Visning"
        )

        view_layout = QVBoxLayout()

        self.enable_cluster = QCheckBox(
            "Aktiver clustering av punkt"
        )

        self.enable_cluster.setChecked(
            True
        )

        self.open_attribute_table = QCheckBox(
            "Åpne attributtabell etter import"
        )

        view_layout.addWidget(
            self.enable_cluster
        )

        view_layout.addWidget(
            self.open_attribute_table
        )

        view_group.setLayout(
            view_layout
        )

        layout.addWidget(
            view_group
        )

        #
        # Lagring
        #

        storage_group = QGroupBox(
            "Lagringsmål"
        )

        storage_layout = QVBoxLayout()

        self.memory_radio = QRadioButton(
            "Midlertidige lag"
        )

        self.memory_radio.setChecked(
            True
        )

        self.gpkg_radio = QRadioButton(
            "GeoPackage"
        )

        self.postgis_radio = QRadioButton(
            "PostGIS"
        )

        storage_layout.addWidget(
            self.memory_radio
        )

        storage_layout.addWidget(
            self.gpkg_radio
        )

        storage_layout.addWidget(
            self.postgis_radio
        )

        storage_group.setLayout(
            storage_layout
        )

        layout.addWidget(
            storage_group
        )

        #
        # GeoPackage
        #

        gpkg_group = QGroupBox(
            "GeoPackage"
        )

        gpkg_layout = QHBoxLayout()

        self.gpkg_path = QLineEdit()

        btn_gpkg = QPushButton(
            "Velg fil..."
        )

        btn_gpkg.clicked.connect(
            self.select_gpkg
        )

        gpkg_layout.addWidget(
            self.gpkg_path
        )

        gpkg_layout.addWidget(
            btn_gpkg
        )

        gpkg_group.setLayout(
            gpkg_layout
        )

        layout.addWidget(
            gpkg_group
        )

        #
        # PostGIS
        #

        postgis_group = QGroupBox(
            "PostGIS"
        )

        postgis_layout = QVBoxLayout()

        postgis_layout.addWidget(
            QLabel(
                "QGIS-tilkobling"
            )
        )

        self.connection_combo = QComboBox()

        postgis_layout.addWidget(
            self.connection_combo
        )

        postgis_group.setLayout(
            postgis_layout
        )

        layout.addWidget(
            postgis_group
        )

        self.load_connections()

        #
        # Knapper
        #

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Ok
            |
            QDialogButtonBox.StandardButton.Cancel
        )

        buttons.accepted.connect(
            self.accept
        )

        buttons.rejected.connect(
            self.reject
        )

        layout.addWidget(
            buttons
        )

    def load_connections(self):

        self.connection_combo.clear()

        settings = QgsSettings()

        settings.beginGroup(
            "PostgreSQL/connections"
        )

        connections = sorted(
            settings.childGroups()
        )

        settings.endGroup()

        self.connection_combo.addItem(
            ""
        )

        for connection in connections:

            self.connection_combo.addItem(
                connection
            )

    def select_csv(self):

        filename, _ = (
            QFileDialog.getOpenFileName(
                self,
                "Velg Artskart CSV",
                "",
                "CSV (*.csv)"
            )
        )

        if filename:

            self.csv_path.setText(
                filename
            )

    def select_gpkg(self):

        filename, _ = (
            QFileDialog.getSaveFileName(
                self,
                "Velg GeoPackage",
                "",
                "GeoPackage (*.gpkg)"
            )
        )

        if filename:

            if not filename.lower().endswith(
                ".gpkg"
            ):
                filename += ".gpkg"

            self.gpkg_path.setText(
                filename
            )

    def get_values(self):

        return {

            "csv_path":
                self.csv_path.text(),

            "layer_name":
                self.layer_name.text(),

            "load_points":
                self.load_points.isChecked(),

            "load_polygons":
                self.load_polygons.isChecked(),

            "enable_cluster":
                self.enable_cluster.isChecked(),

            "open_attribute_table":
                self.open_attribute_table.isChecked(),

            "storage":
                (
                    "memory"
                    if self.memory_radio.isChecked()
                    else
                    "gpkg"
                    if self.gpkg_radio.isChecked()
                    else
                    "postgis"
                ),

            "gpkg_path":
                self.gpkg_path.text(),

            "connection":
                self.connection_combo.currentText()
        }