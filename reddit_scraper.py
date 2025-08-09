import asyncpraw
import re
from datetime import datetime, timedelta, timezone
from collections import defaultdict
from video_metadata import extract_direct_video_url

limit = 400  # Default limit for fetching posts

class RedditScraper:
    def __init__(self, client_id, client_secret, user_agent, subreddit="soccer"):
        self.reddit = asyncpraw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent,
        )
        self.subreddit = subreddit

    def extract_match_key(self, title):
        if "Post Match Thread:" in title:
            # Extract teams from "Post Match Thread: TeamA vs TeamB"
            return "Post Match Thread:";
        if "Match Thread:" in title:
            # Extract teams from "Match Thread: TeamA vs TeamB"
            return "Match Thread:";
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

    async def fetch_goal_posts(self, keywords=None):
        # keywords = keywords or ["goal", "scores", "scored", "golazo", "score", "assist"]
        # This pattern matches scorelines like 2-[2], [2]-1, 1-0, etc.
        scoreline_pattern = re.compile(r"\b\d+\s*-\s*\[\d+\]|\[\d+\]\s*-\s*\d+|\d+\s*-\s*\d+\b")
        
        subreddit = await self.reddit.subreddit(self.subreddit)
        try:
            grouped_posts = defaultdict(list)
            # lets change the limit to search by date 
            yesterday = datetime.now(timezone.utc) - timedelta(days=1)
            start_time = int(yesterday.timestamp())
            generator_kwargs = {
                "params": {"before": start_time},
            }
            postnr = 0
              
            # async for post in subreddit.new(limit=limit):
            # Fetch posts from the subreddit
            async for post in subreddit.search(
                # " OR ".join(keywords),
                "*",
                sort="new",
                # Use the time filter to get posts from the last day
                time_filter="day",
                # Use the limit defined at the top
                limit=limit,
                **generator_kwargs
            ):
                postnr += 1
                
                title = post.title
                created_at = datetime.fromtimestamp(post.created_utc, timezone.utc)
                # Only include posts with a scoreline in the title
                if scoreline_pattern.search(title):
                    match_key = self.extract_match_key(title)
                    direct_url = None
                    if "streamain.com" in post.url:
                        try:
                            direct_url = await extract_direct_video_url(post.url)
                        except Exception:
                            direct_url = None
                    if "v.redd.it" in post.url:
                        direct_url = post.url + '/DASH_720.mp4'
                    grouped_posts[match_key].append({
                        "title": title,
                        "url": post.url,
                        "permalink": f"https://reddit.com{post.permalink}",
                        "created_utc": created_at.strftime("%Y-%m-%d %H:%M:%S"),
                        "direct_video_url": direct_url,
                    })
            await self.reddit.close()
            
            ordered_keys = sorted(grouped_posts.keys(), key=lambda k: "Post Match Thread:" in k, reverse=True)
            ordered_keys = sorted(ordered_keys, key=lambda k: "Other" in k, reverse=True)
            grouped_posts = {key: grouped_posts[key] for key in ordered_keys}
            
            return dict(grouped_posts)
        except asyncpraw.exceptions.PRAWException as e:
            print(f"Error fetching posts: {e}")
            return {}
    
    async def fetch_transfer_posts(self):
        keywords = ["transfer", "signs", "joins", "deal", "loan", "move", "contract"]
        transfer_pattern = re.compile(r"(?P<player>[A-Z][a-z]+(?:\s[A-Z][a-z]+)*)\s(?:joins|signs for|moves to|transfer(?:red)? to)\s(?P<team>[A-Z][a-zA-Z\s]+)", re.IGNORECASE)
        subreddit = await self.reddit.subreddit(self.subreddit)
        
        posts = []
        yesterday = datetime.now(timezone.utc) - timedelta(days=1)
        start_time = int(yesterday.timestamp())
        generator_kwargs_transfers = {
            "params": {"before": start_time},
        }
        # async for post in subreddit.new(limit=limit):
        async for post in subreddit.search(
            " OR ".join(keywords),
            sort="new",
            time_filter="day",
            limit=limit,
            **generator_kwargs_transfers
        ):
            title = post.title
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