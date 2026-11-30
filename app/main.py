from pprint import pprint
import traceback
import subprocess
import json
import argparse
import os
import sys
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

API_KEY = os.getenv(key="OPENROUTER_API_KEY")
BASE_URL = os.getenv(key="OPENROUTER_BASE_URL", default="https://openrouter.ai/api/v1")
MODEL = os.getenv(key="MODEL", default="anthropic/claude-haiku-4.5")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("-p", required=True)
    args = p.parse_args()

    if not API_KEY:
        raise RuntimeError("OPENROUTER_API_KEY is not set")

    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)

    tools = [
        {
            "type": "function",
            "function": {
                "name": "Read",
                "description": "Read and return the contents of a file",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "The path to the file to read",
                        }
                    },
                    "required": ["file_path"],
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "Write",
                "description": "Write content to a file",
                "parameters": {
                    "type": "object",
                    "required": ["file_path", "content"],
                    "properties": {
                        "file_path": {
                            "type": "string",
                            "description": "The path of the file to write to",
                        },
                        "content": {
                            "type": "string",
                            "description": "The content to write to the file",
                        },
                    },
                },
            },
        },
        {
            "type": "function",
            "function": {
                "name": "Bash",
                "description": "Execute a shell command",
                "parameters": {
                    "type": "object",
                    "required": ["command"],
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "The command to execute",
                        }
                    },
                },
            },
        },
    ]
    # tool_list = [t["function"]["name"] for t in tools]

    def read_file(path: str):
        try:
            with open(path, "r") as file:
                content = file.read()
        except:
            tb = traceback.format_exc()
            return tb
        return content

    def write_file(path: str, content: str):
        try:
            with open(path, "w") as file:
                file.write(content)
        except:
            tb = traceback.format_exc()
            return tb
        return content

    def bash_command(command: str):
        try:
            output = subprocess.run(
                command, shell=True, capture_output=True, text=True, check=True
            )
            # print("**********")
            # print(output.returncode)
            # print(f"{output.stdout=}")
            # print("**********")
        except:
            tb = traceback.format_exc()
            return tb
        return f"{output.returncode=}, {output.stdout
        =}, {output.stderr=}"

    messages = [{"role": "user", "content": args.p}]
    tool_calls = []
    i = 0
    while tool_calls is not None and i <= 5:
        i += 1
        if tool_calls != []:
            tool_call = chat.choices[0].message.tool_calls[0]
            tool_call_id = tool_call.id
            tool_name = tool_call.function.name
            tool_arg = json.loads(tool_call.function.arguments)
            if tool_name == "Read":
                read_outcome = read_file(tool_arg["file_path"])
                # print(file_content)
                tool_output = {
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "content": read_outcome,
                }
            elif tool_name == "Write":
                write_outcome = write_file(tool_arg["file_path"], tool_arg["content"])
                tool_output = {
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "content": write_outcome,
                }
            elif tool_name == "Bash":
                bash_outcome = bash_command(tool_arg["command"])
                tool_output = {
                    "role": "tool",
                    "tool_call_id": tool_call_id,
                    "content": bash_outcome,
                }
            messages += [tool_output]
        # pprint(messages)
        # print("=======")
        chat = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools,
        )
        tool_calls = chat.choices[0].message.tool_calls
        messages += [chat.choices[0].message.model_dump()]

    print(chat.choices[0].message.content)
    return 0


if __name__ == "__main__":
    main()
