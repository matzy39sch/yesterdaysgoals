from setuptools import setup, find_packages

setup(
    name="yesterdaysgoals",
    version="0.1.0",
    description="Fetch and display soccer goal and transfer posts from Reddit's r/soccer.",
    author="Your Name",
    license="MIT",
    packages=find_packages(),
    install_requires=[
        "asyncpraw",
        "yt-dlp",
        "fastapi",
        "uvicorn",
        "jinja2",
        "python-dotenv",
    ],
    include_package_data=True,
    entry_points={
        "console_scripts": [
            "yesterdaysgoals-cli = main:main",
        ],
    },
    python_requires=">=3.8",
)