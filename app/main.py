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
    ]
    # tool_list = [t["function"]["name"] for t in tools]

    def read_file(path: str):
        try:
            with open(path, "r") as file:
                content = file.read()
        except:
            tb = sys.exception().__traceback__
            return tb
        return content

    def write_file(path: str, content: str):
        try:
            with open(path, "w") as file:
                file.write(content)
        except:
            tb = sys.exception().__traceback__
            return tb
        return content

    # chat = client.chat.completions.create(
    #     # model="anthropic/claude-haiku-4.5",
    #     model=MODEL,
    #     messages=[{"role": "user", "content": args.p}],
    #     tools=tools,
    # )

    # if not chat.choices or len(chat.choices) == 0:
    #     raise RuntimeError("no choices in response")

    # print(chat.choices[0].message)
    # print("=" * 6)
    # print(chat.choices[0].message.content)

    # No tool call
    # if chat.choices[0].message.tool_calls is None:
    #     print(chat.choices[0].message.content)
    #     return 0
    # print(chat.choices[0].message.tool_calls)
    # print("=" * 6)
    # tool_call = chat.choices[0].message.tool_calls[0]

    # print(tool_call.function.name)
    # print("=" * 6)
    # print(tool_call.function.arguments)
    # print("=" * 6)
    # print(json.loads(tool_call.function.arguments))
    # print("=" * 6)
    # tool_call_id = tool_call.id
    # tool_name = tool_call.function.name  # to match against tool list
    # tool_arg = json.loads(tool_call.function.arguments)
    # if tool_name == "Read":
    #     file_content = read(tool_arg["file_path"])
    #     print(file_content)
    #     tool_output = {
    #         "role": "tool",
    #         "tool_call_id": tool_call_id,
    #         "content": file_content,
    #     }

    # input = (
    #     [{"role": "user", "content": args.p}]
    #     + [chat.choices[0].message.model_dump()]
    #     + [tool_output]
    # )
    # print(input)

    # while tool_call:
    #     response = client.chat.completions.create(
    #         model=MODEL,
    #         messages=[{"role": "user", "content": args.p}],
    #         tools=tools,
    #     )
    #     message =
    # You can use print statements as follows for debugging, they'll be visible when running tests.
    # print("Logs from your program will appear here!", file=sys.stderr)

    messages = [{"role": "user", "content": args.p}]
    tool_calls = []
    while tool_calls is not None:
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
            messages += [tool_output]
        # print(messages, "\n", "=======")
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
