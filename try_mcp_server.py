# Connects to the MCP server the way an AI app would, then uses its tools.
# There's no AI in this file. You pick the tools yourself, so you can see what MCP does.
#
# Before running:
#   1. Start the Blog API (dotnet run, in the Blog.API folder)
#   2. pip install -U "mcp>=2" requests

import asyncio
import sys

from mcp import Client, StdioServerParameters

# How to start the server. sys.executable is the Python you're using right now,
# so the server gets the same installed packages.
SERVER = StdioServerParameters(command=sys.executable, args=["blog_mcp_server.py"])


# async and await mean "wait here until the server replies"
async def main():
    async with Client(SERVER) as client:
        # Ask the server what it can do. This file never names the tools in advance.
        tool_list = await client.list_tools()
        print("Tools this server offers:")
        for tool in tool_list.tools:
            print(f"  {tool.name}: {tool.description}")

        posts = await client.call_tool("list_posts", {})
        print("\nYour posts:")
        print(posts.content[0].text)

        # input() returns text, but the tool needs a whole number
        post_id = int(input("\nWhich post id do you want to read? "))
        post = await client.call_tool("read_post", {"post_id": post_id})
        print()
        print(post.content[0].text)


asyncio.run(main())
