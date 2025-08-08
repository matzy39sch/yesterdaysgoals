import asyncpraw
import re
from datetime import datetime, timedelta, timezone
from collections import defaultdict

class RedditScraper:
    def __init__(self, client_id, client_secret, user_agent, subreddit="soccer"):
        self.reddit = asyncpraw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        self.subreddit = subreddit

    def extract_match_key(self, title):
        # Try to extract from scoreline pattern: "TeamA [x]-y TeamB" or "TeamA x-y TeamB"
        scoreline = re.match(
            r"^(?P<team1>[A-Za-z0-9 .\-']+?)\s*(?:\[\d+\]|\d+)?\s*-\s*(?:\[\d+\]|\d+)?\s*(?P<team2>[A-Za-z0-9 .\-']+)",
            title
        )
        if scoreline:
            team1 = scoreline.group("team1").strip()
            team2 = scoreline.group("team2").strip().split("-")[0]
            return f"{team1} vs {team2}"
        # Try to extract from "vs" pattern: "TeamA vs TeamB"
        vs_pattern = re.match(
            r"^(?P<team1>[A-Za-z0-9 .\-']+?)\s+vs\.?\s+(?P<team2>[A-Za-z0-9 .\-']+)",
            title, re.IGNORECASE
        )
        if vs_pattern:
            team1 = vs_pattern.group("team1").strip()
            team2 = vs_pattern.group("team2").strip().split("-")[0]
            return f"{team1} vs {team2}"
        print (f"Could not extract teams from title: {title}")
        # Fallback: part before the first " - "
        if " - " in title or " | " in title:
            # Only take the part before the first " - ", then try to extract teams again
            before_dash = title.split(" - ")[0].strip()
            if not before_dash:
                before_dash = title.split(" | ")[0].strip()  # Fallback to first part before " | "
            # Try scoreline pattern again on this substring
            scoreline = re.match(
                r"^(?P<team1>[A-Za-z0-9 .\-']+?)\s*(?:\[\d+\]|\d+)?\s*-\s*(?:\[\d+\]|\d+)?\s*(?P<team2>[A-Za-z0-9 .\-']+)",
                before_dash
            )
            if scoreline:
                team1 = scoreline.group("team1").strip()
                team2 = scoreline.group("team2").strip()
                return f"{team1} vs {team2}"
            # Try to extract from "vs" pattern: "TeamA vs TeamB"
            vs_pattern = re.match(
                r"^(?P<team1>[A-Za-z0-9 .\-']+?)\s+vs\.?\s+(?P<team2>[A-Za-z0-9 .\-']+)",
                before_dash, re.IGNORECASE
            )
            if vs_pattern:
                team1 = vs_pattern.group("team1").strip()
                team2 = vs_pattern.group("team2").strip()
                return f"{team1} vs {team2}"
            return before_dash or "Other"
        return "Other"

    async def fetch_goal_posts(self, keywords=None, limit=200, days_ago=1):
        keywords = keywords or ["goal", "scores", "scored", "golazo", "score", "assist"]
        # This pattern matches scorelines like 2-[2], [2]-1, 1-0, etc.
        scoreline_pattern = re.compile(r"\b\d+\s*-\s*\[\d+\]|\[\d+\]\s*-\s*\d+|\d+\s*-\s*\d+\b")
        subreddit = await self.reddit.subreddit(self.subreddit)
        now = datetime.now(timezone.utc)
        target_day = now - timedelta(days=days_ago)
        start = datetime(target_day.year, target_day.month, target_day.day, tzinfo=timezone.utc)
        end = start + timedelta(days=1)

        grouped_posts = defaultdict(list)
        async for post in subreddit.new(limit=limit):
            created = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)
            title = post.title
            # Only include posts with a scoreline in the title
            if start <= created < end and scoreline_pattern.search(title):
                match_key = self.extract_match_key(title)
                # print(f"Match key: {match_key}")
                grouped_posts[match_key].append({
                    "title": title,
                    "url": post.url,
                    "permalink": f"https://reddit.com{post.permalink}",
                    "created_utc": post.created_utc,
                })
        await self.reddit.close()
        return dict(grouped_posts)
    
    async def fetch_transfer_posts(self, limit=200, days_ago=1):
        keywords = ["transfer", "signs", "joins", "deal", "loan", "move", "contract"]
        transfer_pattern = re.compile(r"(?P<player>[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s(?:joins|signs for|moves to|transfer(?:red)? to)\s(?P<team>[A-Z][a-zA-Z\s]+)", re.IGNORECASE)
        subreddit = await self.reddit.subreddit(self.subreddit)
        now = datetime.now(timezone.utc)
        target_day = now - timedelta(days=days_ago)
        start = datetime(target_day.year, target_day.month, target_day.day, tzinfo=timezone.utc)
        end = start + timedelta(days=1)

        posts = []
        async for post in subreddit.new(limit=limit):
            created = datetime.fromtimestamp(post.created_utc, tz=timezone.utc)
            title = post.title
            if start <= created < end:
                if any(kw in title.lower() for kw in keywords):
                    match = transfer_pattern.search(title)
                    player = match.group("player") if match else None
                    team = match.group("team") if match else None
                    posts.append({
                        "title": title,
                        "url": post.url,
                        "permalink": f"https://reddit.com{post.permalink}",
                        "created_utc": post.created_utc,
                        "player": player,
                        "team": team,
                    })
        await self.reddit.close()
        return posts