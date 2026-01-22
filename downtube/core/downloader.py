import yt_dlp
import os
import requests

class YouTubeService:
    def __init__(self, download_path):
        self.download_path = download_path
        self.ensure_directory()

    def set_download_path(self, path):
        self.download_path = path
        self.ensure_directory()

    def ensure_directory(self):
        if not os.path.exists(self.download_path):
            os.makedirs(self.download_path)

    def get_video_info(self, url):
        """Fetches basic info about the video."""
        ydl_opts = {'quiet': True, 'no_warnings': True}
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=False)
                return {
                    'title': info.get('title', 'Unknown'),
                    'thumbnail': info.get('thumbnail'),
                    'description': info.get('description', 'No description'),
                    'duration': info.get('duration'),
                    'formats': info.get('formats', []) 
                }
        except Exception as e:
            print(f"Error fetching info: {e}")
            return None

    def search(self, query, limit=5):
        """Searches YouTube and returns a list of results."""
        ydl_opts = {
            'quiet': True, 
            'no_warnings': True, 
            'extract_flat': True, 
            'default_search': 'ytsearch'
        }
        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                # ytsearch{limit}:{query}
                search_query = f"ytsearch{limit}:{query}"
                info = ydl.extract_info(search_query, download=False)
                results = []
                if 'entries' in info:
                    for entry in info['entries']:
                        results.append({
                            'title': entry.get('title'),
                            'url': entry.get('url'),
                            'id': entry.get('id'),
                            'thumbnail': entry.get('thumbnails')[0]['url'] if entry.get('thumbnails') else None
                        })
                return results
        except Exception as e:
            print(f"Search error: {e}")
            return []

    def download(self, url, format_type, progress_hook=None):
        """
        Downloads the video.
        format_type: 'video_best', 'audio_best', 'mp4_1080', etc.
        """
        
        # Configure options based on format_type
        ydl_opts = {
            'outtmpl': os.path.join(self.download_path, '%(title)s.%(ext)s'),
            'progress_hooks': [progress_hook] if progress_hook else [],
            'quiet': True,
            'no_warnings': True,
        }

        if format_type == 'audio_mp3':
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        elif format_type == 'video_best':
            ydl_opts.update({
                'format': 'bestvideo+bestaudio/best',
            })
        elif format_type == 'video_mp4':
             ydl_opts.update({
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
            })
        
        # We can add more specific quality options if needed

        try:
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(url, download=True)
                filename = ydl.prepare_filename(info)
                # If audio conversion happens, the extension might change
                if format_type == 'audio_mp3':
                     filename = os.path.splitext(filename)[0] + '.mp3'
                
                return {
                    'title': info.get('title'),
                    'filepath': filename
                }
        except Exception as e:
            raise e
