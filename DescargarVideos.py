import yt_dlp
import os

def Download(link: str) -> str:
    ydl_opts = {
        "windowsfilenames": True,
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        'merge_output_format': 'mp4',
        "cookies": "cookies.txt",  # <- archivo con tus cookies exportadas
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filepath = ydl.prepare_filename(info)
        filepath = os.path.splitext(filepath)[0] + ".mp4"
        return filepath

def DownloadOnlyMP4(link: str) -> str:
    ydl_opts = {
        "windowsfilenames": True,
        'format': 'bestvideo[ext=mp4]+bestaudio/best[ext=mp4]',
        'merge_output_format': 'mp4',
        'noplaylist': True,
        "cookies": "cookies.txt",  # <- archivo con tus cookies exportadas
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filepath = ydl.prepare_filename(info)
        filepath = os.path.splitext(filepath)[0] + ".mp4"
        return filepath

def DownloadOnlyMP3(link: str) -> str:
    ydl_opts = {
        "windowsfilenames": True,
        "format": "bestaudio/best",
        "noplaylist": True,
        "cookies": "cookies.txt",  # <- archivo con tus cookies exportadas
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }]
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filepath = ydl.prepare_filename(info)
        filepath = os.path.splitext(filepath)[0] + ".mp3"
        return filepath

def CentroDescargas(formato, link: str) -> str:
    if formato == "full":
        return Download(link)
    if formato == "mp4":
        return DownloadOnlyMP4(link)
    if formato == "mp3":
        return DownloadOnlyMP3(link)
