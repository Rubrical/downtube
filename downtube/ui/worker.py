from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtGui import QPixmap
import requests

class DownloadWorker(QThread):
    progress = pyqtSignal(str) 
    finished = pyqtSignal(dict) 
    error = pyqtSignal(str)

    def __init__(self, service, url, format_type):
        super().__init__()
        self.service = service
        self.url = url
        self.format_type = format_type

    def run(self):
        def progress_hook(d):
            if d['status'] == 'downloading':
                p = d.get('_percent_str', '0%').replace('%','')
                self.progress.emit(f"Baixando: {p}%")
            elif d['status'] == 'finished':
                self.progress.emit("Processando/Convertendo...")

        try:
            result = self.service.download(self.url, self.format_type, progress_hook)
            self.finished.emit(result)
        except Exception as e:
            self.error.emit(str(e))

class SearchWorker(QThread):
    results_ready = pyqtSignal(list)
    error = pyqtSignal(str)

    def __init__(self, service, query):
        super().__init__()
        self.service = service
        self.query = query

    def run(self):
        try:
            results = self.service.search(self.query)
            self.results_ready.emit(results)
        except Exception as e:
            self.error.emit(str(e))

class InfoWorker(QThread):
    info_ready = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, service, url):
        super().__init__()
        self.service = service
        self.url = url

    def run(self):
        try:
            info = self.service.get_video_info(self.url)
            if info:
                self.info_ready.emit(info)
            else:
                self.error.emit("Não foi possível obter informações do vídeo.")
        except Exception as e:
            self.error.emit(str(e))

class ImageWorker(QThread):
    image_ready = pyqtSignal(QPixmap, str) # pixmap, url_key

    def __init__(self, url, key):
        super().__init__()
        self.url = url
        self.key = key

    def run(self):
        try:
            data = requests.get(self.url).content
            pixmap = QPixmap()
            pixmap.loadFromData(data)
            self.image_ready.emit(pixmap, self.key)
        except:
            pass
