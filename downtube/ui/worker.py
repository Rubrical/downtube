from PyQt6.QtCore import QThread, pyqtSignal

class DownloadWorker(QThread):
    progress = pyqtSignal(str) # For status updates like "Downloading: 45%" or "Converting..."
    finished = pyqtSignal(dict) # Returns dict with title, filepath etc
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
