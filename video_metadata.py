import asyncio
import yt_dlp

async def fetch_video_metadata(url):
    loop = asyncio.get_event_loop()
    def _get_info():
        ydl_opts = {"quiet": True, "skip_download": True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(url, download=False)
    return await loop.run_in_executor(None, _get_info)