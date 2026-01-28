"""
Script to discover all Notion MCP tools and their argument schemas.
This shows you EXACTLY what parameters each tool expects!
"""

import asyncio
import os
import shutil
import json
from dotenv import load_dotenv
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession

load_dotenv()

async def discover_notion_tools():
    """Connect to Notion MCP and write all tools with their arguments to a file."""
    
    # 1. Setup connection
    npx_path = shutil.which("npx")
    if not npx_path:
        raise FileNotFoundError("npx not found. Install Node.js first.")
    
    notion_api_key = os.getenv("NOTION_API_KEY")
    if not notion_api_key:
        raise ValueError("NOTION_API_KEY not found in .env")
    
    server_params = StdioServerParameters(
        command=npx_path,
        args=["-y", "@notionhq/notion-mcp-server"],
        env={
            "NOTION_TOKEN": notion_api_key,
            "PATH": os.environ.get("PATH", "")
        }
    )
    
    # Open file for writing
    output_file = "notion_tools_reference.txt"
    
    with open(output_file, "w", encoding="utf-8") as f:
        print("🔌 Connecting to Notion MCP server...")
        f.write("🔌 Connecting to Notion MCP server...\n\n")
        
        # 2. Connect and discover
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                
                # 3. Get all tools
                tools_response = await session.list_tools()
                tools = tools_response.tools
                
                print(f"✅ Found {len(tools)} tools! Writing to {output_file}...")
                f.write(f"✅ Found {len(tools)} tools!\n\n")
                f.write("=" * 80 + "\n")
                
                # 4. Write each tool's details to file
                for i, tool in enumerate(tools, 1):
                    f.write(f"\n{i}. 📦 {tool.name}\n")
                    f.write(f"   Description: {tool.description}\n")
                    
                    # The inputSchema tells you what arguments to pass!
                    f.write(f"\n   📋 Input Schema (Arguments):\n")
                    
                    # Pretty print the schema
                    schema = tool.inputSchema
                    f.write(f"   {json.dumps(schema, indent=6)}\n")
                    
                    # Extract required fields
                    if "required" in schema:
                        f.write(f"\n   ⚠️  Required fields: {schema['required']}\n")
                    
                    # Extract optional fields
                    if "properties" in schema:
                        optional_fields = [
                            field for field in schema["properties"].keys()
                            if field not in schema.get("required", [])
                        ]
                        if optional_fields:
                            f.write(f"   ℹ️  Optional fields: {optional_fields}\n")
                    
                    f.write("\n" + "-" * 80 + "\n")
                
                f.write("\n✨ Now you know exactly what arguments each tool needs!\n")
        
        print(f"✅ Done! Output saved to: {output_file}")

if __name__ == "__main__":
    asyncio.run(discover_notion_tools())
