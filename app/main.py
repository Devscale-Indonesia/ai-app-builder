from agents import Agent, Runner
from agents.items import ItemHelpers
from agents.mcp import MCPServerStdio
from prompts import AGENT_PROMPT
from tools.check_server import check_server
from tools.init_sandbox import setup_sandbox
from utils import runner_config


async def main():
    messages = []

    async with MCPServerStdio(
        params={
            "command": "npx",
            "args": [
                "-y",
                "@modelcontextprotocol/server-filesystem",
                "/Volumes/indrazm/devscale/bootcamp/batch2ai/ai-app-builder/sandbox",
            ],
        }
    ) as server:
        while True:
            user_input = input("User: ")
            messages.append({"role": "user", "content": user_input})

            agent = Agent(
                name="Code Agent",
                instructions=AGENT_PROMPT,
                tools=[check_server, setup_sandbox],
                mcp_servers=[server],
            )

            runner = Runner.run_streamed(
                agent, input=user_input, run_config=runner_config
            )  # noqa
            async for event in runner.stream_events():
                # We'll ignore the raw responses event deltas
                if event.type == "raw_response_event":
                    continue
                # When the agent updates, print that
                elif event.type == "agent_updated_stream_event":
                    print(f"Agent updated: {event.new_agent.name}")
                    continue
                # When items are generated, print them
                elif event.type == "run_item_stream_event":
                    if event.item.type == "tool_call_item":
                        print("-- Tool was called")
                    elif event.item.type == "tool_call_output_item":
                        print(f"-- Tool output: {event.item.output}")
                    elif event.item.type == "message_output_item":
                        print(
                            f"-- Message output:\n {ItemHelpers.text_message_output(event.item)}"  # noqa
                        )
                    else:
                        pass  # Ignore other event types

            messages = runner.to_input_list()


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
