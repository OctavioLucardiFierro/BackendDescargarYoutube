import os
import yt_dlp

# cookies.txt es opcional. Si el archivo existe (o se define COOKIES_FILE),
# yt-dlp lo usa; si no, sigue sin cookies en vez de romper como antes.
COOKIES_FILE = os.environ.get("COOKIES_FILE", "cookies.txt")


def _base_opts(outdir: str, progress_hook=None) -> dict:
    opts = {
        "windowsfilenames": True,
        "noplaylist": True,
        "overwrites": True,
        "outtmpl": os.path.join(outdir, "%(title)s.%(ext)s"),
        "quiet": True,
        "no_warnings": True,
    }
    if os.path.exists(COOKIES_FILE):
        opts["cookiefile"] = COOKIES_FILE
    if progress_hook:
        opts["progress_hooks"] = [progress_hook]
    return opts


def Download(link: str, outdir: str = "downloads", progress_hook=None) -> str:
    opts = _base_opts(outdir, progress_hook)
    opts.update({
        "format": "bestvideo[vcodec!*=av01][ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best",
        "merge_output_format": "mp4",
    })
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filepath = ydl.prepare_filename(info)
        return os.path.splitext(filepath)[0] + ".mp4"


def DownloadOnlyMP4(link: str, outdir: str = "downloads", progress_hook=None) -> str:
    opts = _base_opts(outdir, progress_hook)
    opts.update({
        "format": "bestvideo[ext=mp4]+bestaudio/best[ext=mp4]/best",
        "merge_output_format": "mp4",
    })
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filepath = ydl.prepare_filename(info)
        return os.path.splitext(filepath)[0] + ".mp4"


def DownloadOnlyMP3(link: str, outdir: str = "downloads", progress_hook=None) -> str:
    opts = _base_opts(outdir, progress_hook)
    opts.update({
        "format": "bestaudio/best",
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    })
    with yt_dlp.YoutubeDL(opts) as ydl:
        info = ydl.extract_info(link, download=True)
        filepath = ydl.prepare_filename(info)
        return os.path.splitext(filepath)[0] + ".mp3"


def CentroDescargas(formato: str, link: str, outdir: str = "downloads", progress_hook=None) -> str:
    if formato == "full":
        return Download(link, outdir, progress_hook)
    if formato == "mp4":
        return DownloadOnlyMP4(link, outdir, progress_hook)
    if formato == "mp3":
        return DownloadOnlyMP3(link, outdir, progress_hook)
    raise ValueError(f"Formato desconocido: {formato}")
