import os
from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from dotenv import load_dotenv
from reddit_scraper import RedditScraper

load_dotenv()
app = FastAPI()
templates = Jinja2Templates(directory="templates")

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT")

def youtube_id(url):
    # Extracts the video ID from a YouTube URL
    patterns = [
        r"youtube\.com/watch\?v=([^&]+)",
        r"youtu\.be/([^?&]+)"
    ]
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    return ""

templates.env.filters["youtube_id"] = youtube_id

def get_scraper():
    return RedditScraper(REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "posts": [], "menu": "home", "submenu": None, "showIframe": False})

@app.get("/goals", response_class=HTMLResponse)
async def goals(request: Request):
    scraper = get_scraper()
    grouped_posts = await scraper.fetch_goal_posts()
    show_iframe = request.query_params.get("showIframe", "off").lower() == "on"
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "grouped_posts": grouped_posts,
            "menu": "soccer",
            "submenu": "goals",
            "showIframe": show_iframe
        }
    )

@app.get("/transfers", response_class=HTMLResponse)
async def transfers(request: Request):
    scraper = get_scraper()
    posts = await scraper.fetch_transfer_posts()
    return templates.TemplateResponse("index.html", {"request": request, "posts": posts, "menu": "soccer", "submenu": "transfers", "showIframe": False})