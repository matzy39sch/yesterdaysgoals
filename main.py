import asyncio
import os
from dotenv import load_dotenv
from reddit_scraper import RedditScraper
from video_metadata import fetch_video_metadata

load_dotenv()  # Load environment variables from .env

REDDIT_CLIENT_ID = os.getenv("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.getenv("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.getenv("REDDIT_USER_AGENT")

async def main(fetch_video_info=False):
    scraper = RedditScraper(REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET, REDDIT_USER_AGENT)
    posts = await scraper.fetch_yesterdays_goal_posts()
    for post in posts:
        print(f"{post['title']} - {post['url']}")
        if fetch_video_info and "youtube.com" in post["url"]:
            meta = await fetch_video_metadata(post["url"])
            print(f"  Video title: {meta.get('title')}")
            print(f"  Duration: {meta.get('duration')} seconds")

if __name__ == "__main__":
    asyncio.run(main(fetch_video_info=True))