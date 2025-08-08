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

def get_scraper():
    return RedditScraper(REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT)

@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "posts": [], "menu": "home", "submenu": None})

@app.get("/goals", response_class=HTMLResponse)
async def goals(request: Request, days_ago: int = Query(1, ge=0, le=30)):
    scraper = get_scraper()
    grouped_posts = await scraper.fetch_goal_posts(days_ago=days_ago)
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "grouped_posts": grouped_posts,
            "menu": "soccer",
            "submenu": "goals",
            "days_ago": days_ago,
        }
    )

@app.get("/transfers", response_class=HTMLResponse)
async def transfers(request: Request, days_ago: int = Query(1, ge=0, le=30)):
    scraper = get_scraper()
    posts = await scraper.fetch_transfer_posts(days_ago=days_ago)
    return templates.TemplateResponse("index.html", {"request": request, "posts": posts, "menu": "soccer", "submenu": "transfers", "days_ago": days_ago})