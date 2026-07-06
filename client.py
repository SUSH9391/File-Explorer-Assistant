import os
import asyncio
from dotenv import load_dotenv
from langchain_openai import AzureChatOpenAI
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
# Checkpointer: langgraph versions differ; AsyncSqliteSaver may not exist.
try:
    from langgraph.checkpoint.sqlite.aio import AsyncSqliteSaver  # type: ignore
except Exception:  # pragma: no cover
    AsyncSqliteSaver = None  # type: ignore

import aiosqlite


load_dotenv()

llm = AzureChatOpenAI(
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT"),
    azure_deployment=os.getenv("AZURE_OPENAI_LLM_DEPLOYMENT"),
    api_version=os.getenv("AZURE_OPENAI_API_VERSION"),
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
)

server_params = StdioServerParameters(
    command="python",
    args=[os.path.join(os.path.dirname(os.path.abspath(__file__)), "servers", "filehandler.py")],
    transport="stdio",
)

async def main():
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the connection
            await session.initialize()

            # Get tools
            tools = await load_mcp_tools(session)

            config = {"configurable": {"thread_id": "default"}}

            if AsyncSqliteSaver is not None:
                db_path = "chatbot.db"
                async with AsyncSqliteSaver.from_conn_string(db_path) as checkpointer:
                    agent = create_react_agent(llm, tools, checkpointer=checkpointer)
                    while True:
                        user_input = input("Enter your command (or 'exit' to quit): ")
                        if user_input.lower() == 'exit':
                            break
                        response = await agent.ainvoke({"messages": user_input}, config=config)
                        print(f"Agent: {response['messages'][-1].content}")
            else:
                agent = create_react_agent(llm, tools)
                while True:
                    user_input = input("Enter your command (or 'exit' to quit): ")
                    if user_input.lower() == 'exit':
                        break
                    response = await agent.ainvoke({"messages": user_input}, config=config)
                    print(f"Agent: {response['messages'][-1].content}")
            
if __name__ == "__main__":
    asyncio.run(main())
