from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel, QLineEdit, QPushButton, QComboBox, 
    QTabWidget, QTableWidget, QTableWidgetItem, QMessageBox,
    QProgressBar, QHeaderView, QAbstractItemView, QFileDialog
)
from PyQt6.QtCore import Qt, QSize, QSettings
from PyQt6.QtGui import QFont, QIcon
import os
import sys

# Relative import or package import
from downtube.ui.worker import DownloadWorker, SearchWorker

class MainWindow(QMainWindow):
    def __init__(self, download_service, db_manager):
        super().__init__()
        self.service = download_service
        self.db = db_manager
        self.settings = QSettings("Downtube", "DowntubeApp")
        
        self.setWindowTitle("Downtube")
        self.setMinimumSize(850, 650)
        
        # Load Settings
        self.load_settings()
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main Layout
        self.layout = QVBoxLayout(central_widget)
        
        # Header Area with Settings button or Path info
        self.setup_header()

        # Tabs
        self.tabs = QTabWidget()
        self.tabs.setFont(QFont("Arial", 12)) 
        self.layout.addWidget(self.tabs)
        
        self.setup_download_tab()
        self.setup_history_tab()

        # Apply Styles
        self.apply_styles()

    def load_settings(self):
        # Default to ~/downtube if not set
        default_path = os.path.join(os.path.expanduser("~"), "downtube")
        self.download_path = self.settings.value("download_path", default_path)
        
        # Update service
        self.service.set_download_path(self.download_path)

    def setup_header(self):
        header_layout = QHBoxLayout()
        
        self.header_label = QLabel("Downtube")
        header_font = QFont("Arial", 24, QFont.Weight.Bold)
        self.header_label.setFont(header_font)
        header_layout.addWidget(self.header_label)
        
        header_layout.addStretch()
        
        # Path Display / Change
        path_layout = QVBoxLayout()
        path_label = QLabel("Salvar em:")
        path_label.setFont(QFont("Arial", 10))
        path_layout.addWidget(path_label)
        
        path_controls = QHBoxLayout()
        self.path_display = QLineEdit(self.download_path)
        self.path_display.setReadOnly(True)
        self.path_display.setFixedWidth(200)
        path_controls.addWidget(self.path_display)
        
        self.change_path_btn = QPushButton("Alterar")
        self.change_path_btn.setFixedWidth(80)
        self.change_path_btn.clicked.connect(self.change_download_path)
        self.change_path_btn.setStyleSheet("font-size: 12px; padding: 5px;")
        path_controls.addWidget(self.change_path_btn)
        
        path_layout.addLayout(path_controls)
        header_layout.addLayout(path_layout)
        
        self.layout.addLayout(header_layout)

    def change_download_path(self):
        folder = QFileDialog.getExistingDirectory(self, "Selecionar Pasta de Downloads", self.download_path)
        if folder:
            self.download_path = folder
            self.path_display.setText(folder)
            self.settings.setValue("download_path", folder)
            self.service.set_download_path(folder)

    def setup_download_tab(self):
        self.download_tab = QWidget()
        layout = QVBoxLayout(self.download_tab)
        layout.setSpacing(20)
        layout.setContentsMargins(30, 30, 30, 30)

        # Instruction
        instr_label = QLabel("1. Digite o Link ou Nome do vídeo:")
        instr_label.setFont(QFont("Arial", 14))
        layout.addWidget(instr_label)

        # Input + Search
        input_layout = QHBoxLayout()
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("Cole o link aqui ou digite para pesquisar...")
        input_layout.addWidget(self.url_input)
        
        self.search_btn = QPushButton("Pesquisar")
        self.search_btn.clicked.connect(self.perform_search)
        self.search_btn.setStyleSheet("background-color: #2196F3;") 
        input_layout.addWidget(self.search_btn)
        
        layout.addLayout(input_layout)

        # Search Results
        self.results_combo = QComboBox()
        self.results_combo.setPlaceholderText("Selecione um vídeo da pesquisa...")
        self.results_combo.hide()
        self.results_combo.currentIndexChanged.connect(self.on_search_result_selected)
        layout.addWidget(self.results_combo)

        # Format
        format_label = QLabel("2. Escolha o formato:")
        format_label.setFont(QFont("Arial", 14))
        layout.addWidget(format_label)
        
        self.format_combo = QComboBox()
        self.format_combo.addItems([
            "Vídeo (Melhor Qualidade)", 
            "Vídeo (Compatível MP4)", 
            "Áudio (Apenas MP3)"
        ])
        layout.addWidget(self.format_combo)

        # Download Button
        self.download_btn = QPushButton("BAIXAR AGORA")
        self.download_btn.setMinimumHeight(60)
        self.download_btn.clicked.connect(self.start_download)
        layout.addWidget(self.download_btn)

        # Status & Progress
        self.status_label = QLabel("Pronto")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont("Arial", 12))
        layout.addWidget(self.status_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        layout.addWidget(self.progress_bar)

        layout.addStretch()
        self.tabs.addTab(self.download_tab, "Baixar Vídeos")

    def setup_history_tab(self):
        self.history_tab = QWidget()
        layout = QVBoxLayout(self.history_tab)
        
        self.refresh_btn = QPushButton("Atualizar Histórico")
        self.refresh_btn.setStyleSheet("background-color: #FF9800;")
        self.refresh_btn.clicked.connect(self.load_history)
        layout.addWidget(self.refresh_btn)

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["Título", "Formato", "Data", "Status"])
        self.history_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.history_table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.history_table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        layout.addWidget(self.history_table)
        
        self.open_folder_btn = QPushButton("Abrir Pasta de Downloads")
        self.open_folder_btn.setStyleSheet("background-color: #607D8B;")
        self.open_folder_btn.clicked.connect(self.open_downloads_folder)
        layout.addWidget(self.open_folder_btn)

        self.tabs.addTab(self.history_tab, "Histórico")

    def apply_styles(self):
        self.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; 
                color: white; 
                border-radius: 5px;
                padding: 10px;
                font-size: 16px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QLineEdit {
                padding: 8px;
                font-size: 14px;
            }
            QComboBox {
                padding: 8px;
                font-size: 14px;
            }
            QTableWidget {
                font-size: 14px;
            }
        """)

    def perform_search(self):
        query = self.url_input.text().strip()
        if not query:
            return

        if "youtube.com" in query or "youtu.be" in query:
             self.status_label.setText("Link detectado. Pode clicar em Baixar.")
             self.results_combo.hide()
        else:
            self.status_label.setText("Pesquisando...")
            self.search_btn.setEnabled(False)
            self.worker = SearchWorker(self.service, query)
            self.worker.results_ready.connect(self.on_search_results)
            self.worker.error.connect(self.on_error)
            self.worker.start()

    def on_search_results(self, results):
        self.search_btn.setEnabled(True)
        self.status_label.setText(f"Encontrados {len(results)} resultados.")
        self.results_combo.clear()
        self.results_combo.addItem("Selecione um vídeo...", None)
        for res in results:
            self.results_combo.addItem(res['title'], res['url'])
        
        if results:
            self.results_combo.show()
            self.results_combo.showPopup()
        else:
             QMessageBox.information(self, "Pesquisa", "Nenhum vídeo encontrado.")

    def on_search_result_selected(self, index):
        url = self.results_combo.currentData()
        if url:
            self.url_input.setText(url)
            self.status_label.setText("Vídeo selecionado.")

    def get_format_key(self):
        txt = self.format_combo.currentText()
        if "Áudio" in txt:
            return "audio_mp3"
        elif "Compatível" in txt:
            return "video_mp4"
        else:
            return "video_best"

    def start_download(self):
        url = self.url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Aviso", "Por favor, insira um link ou pesquise algo.")
            return

        fmt = self.get_format_key()
        
        self.download_btn.setEnabled(False)
        self.status_label.setText("Iniciando download...")
        self.progress_bar.setValue(0)
        
        self.worker = DownloadWorker(self.service, url, fmt)
        self.worker.progress.connect(self.update_progress)
        self.worker.finished.connect(self.on_download_finished)
        self.worker.error.connect(self.on_error)
        self.worker.start()

    def update_progress(self, msg):
        self.status_label.setText(msg)
        if "%" in msg:
            try:
                val = int(float(msg.split(":")[1].replace("%","").strip()))
                self.progress_bar.setValue(val)
            except:
                pass

    def on_download_finished(self, result):
        self.download_btn.setEnabled(True)
        self.status_label.setText("Download Concluído!")
        self.progress_bar.setValue(100)
        QMessageBox.information(self, "Sucesso", f"Download concluído:\n{result['title']}")
        
        self.db.add_download(
            result['title'], 
            self.url_input.text(), 
            result['filepath'], 
            self.get_format_key()
        )
        self.load_history()
        self.url_input.clear()
        self.results_combo.hide()

    def on_error(self, err_msg):
        self.download_btn.setEnabled(True)
        self.status_label.setText("Erro")
        QMessageBox.critical(self, "Erro", f"Ocorreu um erro: {err_msg}")

    def load_history(self):
        rows = self.db.get_history()
        self.history_table.setRowCount(0)
        for row_idx, row in enumerate(rows):
            self.history_table.insertRow(row_idx)
            title = row[0]
            fmt = row[3]
            date = row[4]
            status = row[5]
            
            self.history_table.setItem(row_idx, 0, QTableWidgetItem(title))
            self.history_table.setItem(row_idx, 1, QTableWidgetItem(fmt))
            self.history_table.setItem(row_idx, 2, QTableWidgetItem(str(date)))
            self.history_table.setItem(row_idx, 3, QTableWidgetItem(status))

    def open_downloads_folder(self):
        path = self.service.download_path
        try:
             os.system(f'xdg-open "{path}"')
        except:
            QMessageBox.warning(self, "Aviso", f"Não foi possível abrir a pasta automaticamente.\nLocal: {path}")

    def showEvent(self, event):
        super().showEvent(event)
        self.load_history()
