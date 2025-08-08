# Yesterday's Goals

A Python app and web dashboard to fetch, group, and display soccer goal and transfer posts from Reddit’s r/soccer.

## Features

- Groups goals by match with team names
- Extracts and highlights transfer news
- Shows Post Match Threads for each match
- Simple web UI (FastAPI + Jinja2)
- Optional video metadata extraction (yt-dlp)
- Easy configuration via `.env`

## Setup

1. **Clone the repository:**
   ```
   git clone https://github.com/matzy39sch/yesterdaysgoals.git
   cd yesterdaysgoals
   ```

2. **Create and activate a virtual environment:**
   ```
   python -m venv .venv
   .venv\Scripts\activate  # On Windows
   ```

3. **Install dependencies:**
   ```
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   - Copy `.env.example` to `.env` and fill in your Reddit API credentials.

## How to Get Reddit API Credentials

1. Go to [https://www.reddit.com/prefs/apps](https://www.reddit.com/prefs/apps) while logged into your Reddit account.
2. Scroll down to **Developed Applications** and click **create another app** or **create app**.
3. Fill in the form:
   - **name**: Choose any name (e.g., yesterdaysgoals)
   - **type**: Select `script`
   - **description**: (optional)
   - **redirect uri**: Use `http://localhost:8080` (required, but not used for scripts)
4. Click **create app**.
5. After creation, you’ll see:
   - **client_id**: The 14-character string under the app’s name
   - **client_secret**: Labeled as `secret`
   - **user_agent**: Any unique string to identify your app (e.g., `yesterdaysgoals-script`)

Copy these values into your `.env` file:

```
REDDIT_CLIENT_ID=your_client_id
REDDIT_CLIENT_SECRET=your_client_secret
REDDIT_USER_AGENT=your_user_agent
```

## Installation with setup.py

You can also install the project as a package using `setup.py`:

```
pip install .
```

Or, for development mode (so changes to the code are reflected immediately):

```
pip install -e .
```

This will install all dependencies listed in `setup.py` automatically.

## Usage

### CLI

```
python main.py
```

### Web App

```
uvicorn web_app:app --reload
```
Then open [http://127.0.0.1:8000/goals](http://127.0.0.1:8000/goals) in your browser.

## License

MIT License. See [LICENSE](LICENSE) for details.

---

*Made for football fans and data enthusiasts!*