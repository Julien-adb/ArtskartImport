from qgis.PyQt.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QPushButton,
    QLabel,
    QLineEdit,
    QFileDialog,
    QRadioButton,
    QGroupBox,
    QCheckBox,
    QDialogButtonBox
)


class CSVtoArtskartDialog(QDialog):

    def __init__(self, parent=None):

        super().__init__(parent)

        self.setWindowTitle(
            "Artskart 3 Import"
        )

        self.resize(650, 450)

        layout = QVBoxLayout(self)

        #
        # CSV
        #

        csv_group = QGroupBox("CSV-fil")

        csv_layout = QHBoxLayout()

        self.csv_path = QLineEdit()

        csv_button = QPushButton(
            "Velg CSV"
        )

        csv_button.clicked.connect(
            self.select_csv
        )

        csv_layout.addWidget(
            self.csv_path
        )

        csv_layout.addWidget(
            csv_button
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
            "F.eks. Bever"
        )

        name_layout.addWidget(
            QLabel(
                "Navn:"
            )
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
        # Importvalg
        #

        import_group = QGroupBox(
            "Importvalg"
        )

        import_layout = QVBoxLayout()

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

        self.enable_cluster = QCheckBox(
            "Aktiver clustering"
        )

        self.enable_cluster.setChecked(
            True
        )

        import_layout.addWidget(
            self.load_points
        )

        import_layout.addWidget(
            self.load_polygons
        )

        import_layout.addWidget(
            self.enable_cluster
        )

        import_group.setLayout(
            import_layout
        )

        layout.addWidget(
            import_group
        )

        #
        # Lagringsmål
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

        gpkg_button = QPushButton(
            "Velg GPKG"
        )

        gpkg_button.clicked.connect(
            self.select_gpkg
        )

        gpkg_layout.addWidget(
            self.gpkg_path
        )

        gpkg_layout.addWidget(
            gpkg_button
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

        postgis_layout = QGridLayout()

        self.host = QLineEdit(
            "localhost"
        )

        self.port = QLineEdit(
            "5432"
        )

        self.database = QLineEdit(
            "artskart"
        )

        self.username = QLineEdit(
            "postgres"
        )

        self.password = QLineEdit()

        self.password.setEchoMode(
            QLineEdit.EchoMode.Password
        )

        postgis_layout.addWidget(
            QLabel("Host"),
            0,
            0
        )

        postgis_layout.addWidget(
            self.host,
            0,
            1
        )

        postgis_layout.addWidget(
            QLabel("Port"),
            1,
            0
        )

        postgis_layout.addWidget(
            self.port,
            1,
            1
        )

        postgis_layout.addWidget(
            QLabel("Database"),
            2,
            0
        )

        postgis_layout.addWidget(
            self.database,
            2,
            1
        )

        postgis_layout.addWidget(
            QLabel("Bruker"),
            3,
            0
        )

        postgis_layout.addWidget(
            self.username,
            3,
            1
        )

        postgis_layout.addWidget(
            QLabel("Passord"),
            4,
            0
        )

        postgis_layout.addWidget(
            self.password,
            4,
            1
        )

        postgis_group.setLayout(
            postgis_layout
        )

        layout.addWidget(
            postgis_group
        )

        #
        # Knapper
        #

        buttons = QDialogButtonBox(
            QDialogButtonBox.Ok |
            QDialogButtonBox.Cancel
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

    def select_csv(self):

        filename, _ = (
            QFileDialog.getOpenFileName(
                self,
                "Velg CSV-fil",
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

            if not filename.endswith(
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

            "host":
                self.host.text(),

            "port":
                self.port.text(),

            "database":
                self.database.text(),

            "username":
                self.username.text(),

            "password":
                self.password.text()
        }