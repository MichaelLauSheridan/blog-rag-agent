# A small AI agent that answers questions by reading my blog.
# Steps: ask Gemini -> it picks a tool -> we run the tool -> send back the result -> repeat.
#
# Before running:
#   1. Start the Blog API (dotnet run, in the Blog.API folder)
#   2. Set GEMINI_API_KEY as an environment variable. Never put the key in this file.
#   3. pip install -U google-genai requests

from google import genai
from blog_tools import list_posts, read_post

MODEL = "gemini-3.5-flash-lite"

# Stops the agent if it keeps calling tools and never answers
MAX_STEPS = 5

# This is all Gemini knows about the tools. It never sees the Python code,
# so the descriptions have to say clearly what each tool is for.
TOOLS = [
    {
        "type": "function",
        "name": "list_posts",
        "description": "List the id and title of every blog post.",
        "parameters": {"type": "object", "properties": {}},
    },
    {
        "type": "function",
        "name": "read_post",
        "description": "Read the full text of one blog post, using its id.",
        "parameters": {
            "type": "object",
            "properties": {"post_id": {"type": "integer"}},
            "required": ["post_id"],
        },
    },
]

# Finds GEMINI_API_KEY by itself
client = genai.Client()


def run_tool(name, arguments):
    # Gemini only sends back a name and arguments. Our code does the real work.
    if name == "list_posts":
        return list_posts()
    if name == "read_post":
        return read_post(arguments["post_id"])
    return f"There is no tool called {name}."


def run_agent(question):
    prompt = (
        "Answer the question using only the blog posts. "
        "Use your tools to find and read them. "
        "If the posts don't have the answer, say you don't know.\n\n"
        f"Question: {question}"
    )
    interaction = client.interactions.create(model=MODEL, input=prompt, tools=TOOLS)

    for step_number in range(1, MAX_STEPS + 1):
        # Collect every tool Gemini asked for in this reply
        tool_calls = []
        for step in interaction.steps:
            if step.type == "function_call":
                tool_calls.append(step)

        # No tool requests means Gemini is done and has written its answer
        if len(tool_calls) == 0:
            return interaction.output_text

        results = []
        for call in tool_calls:
            print(f"Step {step_number}: Gemini chose {call.name} {call.arguments}")
            tool_output = run_tool(call.name, call.arguments)
            results.append({
                "type": "function_result",
                "name": call.name,
                # Matches this result to the request it belongs to
                "call_id": call.id,
                "result": [{"type": "text", "text": tool_output}],
            })

        # previous_interaction_id lets Gemini remember the question and earlier steps
        interaction = client.interactions.create(
            model=MODEL,
            previous_interaction_id=interaction.id,
            input=results,
            tools=TOOLS,
        )

    return "I stopped because the agent used too many steps."


question = input("Ask your blog agent a question: ")
answer = run_agent(question)
print("\nAnswer:")
print(answer)
