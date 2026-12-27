# Adds four sample posts to the local Blog API, so the scripts have something to search.
# Run it once. Running it again adds the same posts twice.

import requests

POSTS_URL = "http://localhost:5062/api/posts"

sample_posts = [
    {"title": "Deploying to Azure",
     "content": "GitHub Actions deploys my API to Azure App Service on every push to main."},
    {"title": "Fixing a 403 error",
     "content": "A 403 error means the server understood the request but refused it. Check your permissions."},
    {"title": "Why I like judo",
     "content": "Judo taught me balance and patience. I train three nights a week."},
    {"title": "Publishing my website",
     "content": "To publish my website, I push to the main branch. GitHub Actions then builds it and deploys it to Azure."},
]

for post in sample_posts:
    response = requests.post(POSTS_URL, json=post)
    response.raise_for_status()
    print(f"Added: {post['title']}")
