import asyncio
import os
import shutil
from dotenv import load_dotenv
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession

# Load environment variables from .env file
load_dotenv()

async def connect_to_notion(notion_api_key: str):
    # 1. Verify npx is installed
    npx_path = shutil.which("npx")
    if not npx_path:
        raise FileNotFoundError("Could not find 'npx'. Make sure Node.js is installed and in your PATH.")

    print(f"Found npx at: {npx_path}")

    # 2. Configure the server
    # We use the official @notionhq/notion-mcp-server package
    server_params = StdioServerParameters(
        command=npx_path,
        args=["-y", "@notionhq/notion-mcp-server"],
        env={
            # The server expects the key in 'NOTION_TOKEN'
            "NOTION_TOKEN": notion_api_key,
            # Ensure the server can find node in the path
            "PATH": os.environ.get("PATH", "")
        }
    )

    print("\nStarting Notion MCP server (this may take a moment first time)...")

    # 3. Start the server and session
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 4. List available tools to verify connection
            print("\n✅ Connection Successful! Listing Tools:")
            tools = await session.list_tools()
            
            for tool in tools.tools:
                print(f"  - {tool.name}: {tool.description[:60]}...")

            # 5. Example: Search for a page (optional)
            # This verifies you actually shared a page with the integration
            # print("\nTesting Search...")
            # search_results = await session.call_tool("notion_search", arguments={"query": "Test"})
            # print(search_results)

if __name__ == "__main__":
    # PASTE YOUR KEY HERE
    MY_KEY = os.getenv("NOTION_API_KEY")
    
    try:
        asyncio.run(connect_to_notion(MY_KEY))
    except Exception as e:
        print(f"\n❌ Error: {e}")