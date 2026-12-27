# Blog RAG and AI Agent

Ask questions about my blog in plain English. The answers come from the posts in my [Blog API](https://github.com/MichaelLauSheridan/BlogAPI), an ASP.NET Core project I built earlier.

I made this to learn how RAG, AI agents and MCP work by building a small version of each.

## What's inside

| File | What it does |
|---|---|
| `rag_blog.py` | **RAG:** finds the 2 closest posts with Gemini embeddings, then answers from them |
| `blog_agent.py` | **AI agent:** Gemini decides which tools to use to find and read posts |
| `blog_mcp_server.py` | **MCP server:** shares the same tools with any app that supports MCP |
| `try_mcp_server.py` | Connects to the MCP server and tries its tools |
| `blog_tools.py` | The two tools: `list_posts` and `read_post` |
| `add_sample_posts.py` | Adds four sample posts to search |

## How each one works

**RAG:** my code decides every step.

```text
question -> embeddings -> closest posts -> cutoff -> Gemini answers from those posts
```

**Agent:** Gemini decides the next step, and my code runs the tool it asks for.

```text
question -> Gemini picks a tool -> my code runs it -> Gemini reads the result -> repeat or answer
```

**MCP:** the agent's tool list is written by hand in one script. The MCP server describes its own tools, so another app can ask what's available instead.

## Example

```text
> python blog_agent.py
Ask your blog agent a question: How do I publish my website?
Step 1: Gemini chose list_posts {}
Step 2: Gemini chose read_post {'post_id': 4}

Answer:
To publish your website, you push to the main branch. GitHub Actions then builds it and deploys it to Azure.
```

## Design choices

- **Cutoff score of 0.55:** in my tests, an unrelated question ("What's the capital of France?") scored about 0.50 to 0.52, and a real match scored 0.60. Posts below 0.55 are dropped, so Gemini never gets asked to answer an unrelated question. It's a starting point from a few tests, not a tuned number.
- **Read-only tools:** the agent can list and read posts, but it can't add, change or delete them.
- **Step limit:** the agent stops after 5 steps, so it can't call tools forever.
- **Missing posts:** if a post doesn't exist, the tool tells Gemini instead of crashing, so it can try another one.

## Run it yourself

You'll need Python 3.10 or newer, the .NET 9 SDK and a [Gemini API key](https://aistudio.google.com/apikey).

1. Start the [Blog API](https://github.com/MichaelLauSheridan/BlogAPI) and leave it running:

   ```powershell
   cd Blog.API
   dotnet run
   ```

2. In a second PowerShell window, open this folder, install the packages and set your key:

   ```powershell
   pip install -r requirements.txt
   $env:GEMINI_API_KEY = "your-key-here"
   ```

3. Add the sample posts. Only run this once, or you'll get duplicates:

   ```powershell
   python add_sample_posts.py
   ```

4. Try each part:

   ```powershell
   python rag_blog.py
   python blog_agent.py
   python try_mcp_server.py
   ```

The MCP part doesn't use Gemini, so it works without a key.

## Limits

- It's a learning project that runs on my own computer, with only a few posts.
- The RAG script creates new embeddings for every post each time it runs. With a lot of posts, I'd save them in a vector database.
- I tested it by hand with a few questions. It doesn't have automated tests yet.

## Built with

Python, Gemini API, MCP Python SDK, scikit-learn and ASP.NET Core (the Blog API).

I built this with Claude, which wrote most of the code. I ran and tested each part, and it runs on the Blog API from my earlier project.
