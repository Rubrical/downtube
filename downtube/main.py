import sys
import os
from PyQt6.QtWidgets import QApplication
from downtube.core.database import DatabaseManager
from downtube.core.downloader import YouTubeService
from downtube.ui.main_window import MainWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Downtube")
    app.setOrganizationName("Downtube")
    
    # We will let QSettings handle the download path persistence, 
    # but we need to initialize the service with *something* first.
    # The MainWindow will update it immediately upon loading settings.
    
    base_dir = os.path.dirname(os.path.abspath(__file__))
    # Database storage could be in XDG_DATA_HOME or local. 
    # For simplicity, keeping it user-local or consistent.
    # Let's put db in the user's home folder config or just local if portable.
    # User requested nice structure. ~/.downtube/ might be good for config/db, but let's stick to simple relative or standardized.
    # To keep it simple for now: save DB in standard User App Data or just alongside for portability if preferred.
    # But since we use home/downtube for downloads, let's put DB there too? No, clutter.
    # Let's use ~/.local/share/downtube or similar?
    # Actually, simplest is to create a .downtube folder in home for metadata if not using package dirs.
    
    config_dir = os.path.join(os.path.expanduser("~"), ".downtube")
    if not os.path.exists(config_dir):
        os.makedirs(config_dir)

    db = DatabaseManager(os.path.join(config_dir, "history.db"))
    
    # Placeholder path, will be overwritten by MainWindow settings
    service = YouTubeService(os.path.join(os.path.expanduser("~"), "downtube"))
    
    window = MainWindow(service, db)
    window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
