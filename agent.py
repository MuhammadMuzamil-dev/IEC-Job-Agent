"""A job-hunting agent: a model, three tools, and a loop.

Run:  uv run agent.py
      uv run agent.py "your own question here"
"""
import json
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

from tools import FUNCTIONS, TOOLS

load_dotenv()  # reads your key and model from the .env file
client = OpenAI(api_key=os.environ["API_KEY"], base_url=os.environ["BASE_URL"], max_retries=4)
MODEL = os.environ["MODEL"]

RULES = """You help the user find a job. Read their profile, search for openings, and pick the best match.
Draft one short, honest letter (under 150 words) for it and save it with save_application.
Use only facts from the profile. Never invent skills or experience.
Prefer jobs at the user's level. Say clearly if the job asks for more than they have.
Finish with: the job you chose, its link, why it fits, and what is missing. Mention himalayas.app as the source."""


def run_agent(question: str, max_steps: int = 8) -> str:
    messages = [
        {"role": "system", "content": RULES},
        {"role": "user", "content": question},
    ]
    for step in range(1, max_steps + 1):
        # 1. Ask the model what to do next.
        reply = client.chat.completions.create(model=MODEL, messages=messages, tools=TOOLS).choices[0].message

        # 2. No tool requested? Then it is giving its final answer. Done.
        if not reply.tool_calls:
            return reply.content

        # 3. Otherwise: remember what it asked for...
        messages.append({
            "role": "assistant",
            "content": reply.content,
            "tool_calls": [
                {"id": c.id, "type": "function",
                 "function": {"name": c.function.name, "arguments": c.function.arguments}}
                for c in reply.tool_calls
            ],
        })
        # 4. ...run each tool ourselves, and hand the results back. Then loop.
        for call in reply.tool_calls:
            args = json.loads(call.function.arguments)
            print(f"step {step}: model calls {call.function.name}({str(args)[:120]})")
            try:
                result = FUNCTIONS[call.function.name](**args)
            except Exception as e:  # a failing tool must not crash the agent
                result = f"error: {e}"
            print(f"         result: {result[:200]}")
            messages.append({"role": "tool", "tool_call_id": call.id, "content": result})

    return "Stopped: too many steps."


if __name__ == "__main__":
    default = "Find one job that fits my profile and draft an application for it."
    question = " ".join(sys.argv[1:]) or default
    print("Q:", question, "\n")
    print("\nA:", run_agent(question))
