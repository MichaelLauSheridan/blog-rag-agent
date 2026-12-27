# An MCP server that shares the two blog tools with any AI app that supports MCP.
# You don't run this file directly. try_mcp_server.py starts it for you.
#
# Don't use print() in this file. The server sends its messages through
# the same output that print() uses, so extra text could break them.

from mcp.server import MCPServer
from blog_tools import list_posts, read_post

server = MCPServer("blog", log_level="WARNING")

# MCP builds each tool's description from the function's name, docstring and
# parameter types, so we don't write a TOOLS list by hand like in blog_agent.py.
server.add_tool(list_posts)
server.add_tool(read_post)

# Only start the server when this file is run directly, not when it's imported
if __name__ == "__main__":
    server.run()
