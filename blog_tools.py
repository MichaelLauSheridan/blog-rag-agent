# Two tools that read posts from the Blog API.
# The agent (blog_agent.py) and the MCP server (blog_mcp_server.py) both use this file.

import requests

POSTS_URL = "http://localhost:5062/api/posts"


def list_posts():
    """List the id and title of every blog post."""
    response = requests.get(POSTS_URL)
    # Stop here with a clear error if the API sent back a 4xx or 5xx code
    response.raise_for_status()

    # Leave out the content, so the model has to pick which post to open
    lines = []
    for post in response.json():
        lines.append(f"{post['id']}: {post['title']}")
    return "\n".join(lines)


def read_post(post_id: int):
    """Read the full text of one blog post, using its id."""
    response = requests.get(f"{POSTS_URL}/{post_id}")

    # Tell the model what went wrong instead of crashing, so it can try another id
    if response.status_code == 404:
        return f"There is no post with id {post_id}."

    response.raise_for_status()
    post = response.json()
    return f"{post['title']}\n{post['content']}"
