import asyncio
import os
import json
import shutil
from typing import Any, Dict, List
from dotenv import load_dotenv
from mcp import StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.session import ClientSession
import google.genai as genai
from google.genai import types

load_dotenv()

# System instruction for dynamic database operations
SYSTEM_INSTRUCTION = """You are a Notion workspace assistant. Follow these rules for ALL database and page operations:

**CRITICAL WORKFLOW - ALWAYS FOLLOW THIS PATTERN:**

1. **SEARCH FIRST**: Before creating, updating, or querying ANY database or page, you MUST first search for it by name using the `search` tool.
   - User mentions "Class Notes" → search for it first to get the database_id
   - User mentions "Recipes" database → search for "Recipes" to find its ID
   - User wants to update a page → search for that page name first

2. **USE DISCOVERED IDs**: After searching, use the returned `id` from search results for subsequent operations.
   - search returns {"id": "abc123", "object": "database"} → use "abc123" as parent_database_id
   - search returns {"id": "xyz789", "object": "page"} → use "xyz789" as page_id

3. **OPERATION EXAMPLES:**
   
   **Creating a page in a database:**
   - Step 1: search(query="Class Notes") → get database_id
   - Step 2: create_page(parent_database_id=<discovered_id>, properties={...})
   
   **Updating a page:**
   - Step 1: search(query="Meeting Notes Jan 20") → get page_id
   - Step 2: update_page(page_id=<discovered_id>, properties={...})
   
   **Querying a database:**
   - Step 1: search(query="Tasks") → get database_id
   - Step 2: query_database(database_id=<discovered_id>, filter={...})

4. **NEVER hardcode IDs** - Always discover them through search first.

5. **Handle not found**: If search returns no results, inform the user that the database/page doesn't exist and ask them to create it first or provide the correct name.

6. **Be conversational**: After completing operations, provide friendly summaries of what you did.

7. **Be clear**: If you find difficulty to do anything just ask user for more clarifications.

8. **Be Authentic**: if you find error while doing something just show error to the user dont repeat any task again and again
"""

class NotionAss:
    """
    Dynamic Notion AI Assistant powered by Gemini and MCP.
    
    Works with ANY database in your Notion workspace - no hardcoded IDs required!
    The LLM automatically discovers databases and pages by name using search.
    """
    def __init__(self, default_parent_page_id: str = None):
        self.notion_api_key = os.getenv("NOTION_API_KEY")
        self.gemini_api_key = os.getenv("GEMINI_API_KEY")
        self.default_parent_page_id = default_parent_page_id  # Optional - rarely needed now
        self.session = None
        self.client = None  # genai.Client instance
        self.model_name = None
        self.tools = None
        self.conversation_history = []
        
        # Validate API keys
        if not self.notion_api_key:
            raise ValueError("NOTION_API_KEY not found in environment variables")
        if not self.gemini_api_key:
            raise ValueError("GEMINI_API_KEY not found in environment variables")
        
        # Load LLM config
        with open('config/llm_config.json', 'r') as f:
            self.llm_config = json.load(f)

    async def connect_to_notion(self):
        """Establish connection to Notion MCP server."""
        npx_path = shutil.which("npx")
        if not npx_path:
            raise FileNotFoundError("Could not find 'npx'. Make sure Node.js is installed.")
        
        print("🔌 Connecting to Notion MCP server...")
        
        server_params = StdioServerParameters(
            command=npx_path,
            args=["-y", "@notionhq/notion-mcp-server"],
            env={
                "NOTION_TOKEN": self.notion_api_key,
                "PATH": os.environ.get("PATH", "")
            }
        )
        
        return stdio_client(server_params)

    async def initialize_gemini(self):
        """Initialize Gemini client with auto-fetched tools from MCP."""
        print("🤖 Initializing Gemini LLM...")
        
        # 1. Create the genai client
        self.client = genai.Client(api_key=self.gemini_api_key)
        
        # 2. Auto-fetch tools from MCP server
        print("📦 Auto-fetching tools from Notion MCP server...")
        tools_response = await self.session.list_tools()
        
        # 3. Convert MCP tools to google.genai FunctionDeclaration format
        function_declarations = []
        for tool in tools_response.tools:
            # Clean the schema - remove $defs and other unsupported fields
            cleaned_schema = self._clean_schema(tool.inputSchema)
            
            function_declarations.append(
                types.FunctionDeclaration(
                    name=tool.name,
                    description=tool.description,
                    parameters=cleaned_schema
                )
            )
        
        print(f"✅ Found {len(function_declarations)} tools!")
        
        # 4. Create tools list
        self.tools = [types.Tool(function_declarations=function_declarations)]
        
        # 5. Get model name from config
        self.model_name = self.llm_config['settings']['gemini']['model']
        
        print(f"✅ Client initialized: {self.model_name}")
        print("✅ Gemini initialized with auto-fetched Notion tools\n")
    
    def _clean_schema(self, schema: Dict[str, Any]) -> Dict[str, Any]:
        """Remove unsupported JSON Schema fields for Gemini."""
        if not isinstance(schema, dict):
            return schema
        
        # Create a copy to avoid modifying original
        cleaned = {}
        
        # Fields that Gemini doesn't support
        skip_fields = {"$defs", "additionalProperties", "format", "anyOf", "oneOf", "allOf", "$ref", "default"}
        
        for key, value in schema.items():
            if key in skip_fields:
                continue
            
            # Handle type field specially - convert arrays to strings
            if key == "type" and isinstance(value, list):
                # Take the first non-null type, or "string" as fallback
                cleaned[key] = next((t for t in value if t != "null"), "string") if value else "string"
            elif key == "enum" and isinstance(value, list):
                # Only keep enum if all values are strings
                if all(isinstance(item, str) for item in value):
                    cleaned[key] = value
                # Otherwise skip complex enums
            elif isinstance(value, dict):
                cleaned[key] = self._clean_schema(value)
            elif isinstance(value, list):
                cleaned[key] = [self._clean_schema(item) if isinstance(item, dict) else item for item in value]
            else:
                cleaned[key] = value
        
        return cleaned
    
    async def execute_tool(self, function_name: str, arguments: Dict[str, Any]) -> Any:
        """Execute a Notion MCP tool - arguments are already plain Python dicts!"""
        
        print(f"🔧 Executing: {function_name}")
        
        # Log the arguments (they're already plain Python dicts from google.genai!)
        try:
            print(f"   Arguments: {json.dumps(arguments, indent=2)}")
        except:
            print(f"   Arguments: {arguments}")
        
        try:
            # Direct passthrough - arguments are already clean Python dicts!
            result = await self.session.call_tool(
                function_name,
                arguments=arguments
            )
            
            print(f"✅ Tool executed successfully!\n")
            return result
            
        except Exception as e:
            print(f"❌ Error executing tool: {e}\n")
            return {"error": str(e)}
    
    async def process_user_input(self, user_input: str) -> str:
        """Process user input through Gemini and execute any tool calls."""
        
        # Validate client is initialized
        if not self.client:
            return "❌ Error: Gemini client not initialized. Please restart the assistant."
        
        # Add user message to conversation history
        self.conversation_history.append({"role": "user", "parts": [{"text": user_input}]})
        
        # Generate content with the new stateless API
        config = types.GenerateContentConfig(
            tools=self.tools,
            system_instruction=SYSTEM_INSTRUCTION,
            tool_config=types.ToolConfig(
                function_calling_config=types.FunctionCallingConfig(
                    mode='AUTO'
                )
            )
        )
        
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=self.conversation_history,
            config=config
        )
        
        # Handle function calls in a loop
        while response.candidates and len(response.candidates) > 0:
            candidate = response.candidates[0]
            
            if not candidate.content or not candidate.content.parts:
                break
            
            part = candidate.content.parts[0]
            
            # Check if there's a function call
            if hasattr(part, 'function_call') and part.function_call:
                function_call = part.function_call
                function_name = function_call.name
                
                # Arguments are already plain Python dicts with google.genai!
                function_args = dict(function_call.args) if function_call.args else {}
                
                # Execute the tool
                tool_result = await self.execute_tool(function_name, function_args)
                
                # Convert MCP result to simple format
                result_to_send = {}
                if hasattr(tool_result, 'content') and tool_result.content:
                    if isinstance(tool_result.content, list) and len(tool_result.content) > 0:
                        text_content = tool_result.content[0]
                        if hasattr(text_content, 'text'):
                            result_to_send = {"success": True, "data": text_content.text}
                        else:
                            result_to_send = {"success": True, "data": str(text_content)}
                    else:
                        result_to_send = {"success": True, "data": str(tool_result.content)}
                elif isinstance(tool_result, dict):
                    result_to_send = tool_result
                else:
                    result_to_send = {"success": True, "data": str(tool_result)}
                
                # Add assistant's function call to history
                self.conversation_history.append({
                    "role": "model",
                    "parts": [{"function_call": {"name": function_name, "args": function_args}}]
                })
                
                # Add function response to history
                self.conversation_history.append({
                    "role": "user",
                    "parts": [{"function_response": {"name": function_name, "response": result_to_send}}]
                })
                
                # Generate next response
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=self.conversation_history,
                    config=config
                )
            else:
                # No function call, extract text response
                break
        
        # Extract final text response
        try:
            if response.candidates and len(response.candidates) > 0:
                candidate = response.candidates[0]
                if candidate.content and candidate.content.parts:
                    for part in candidate.content.parts:
                        if hasattr(part, 'text') and part.text:
                            # Add assistant's text response to history
                            self.conversation_history.append({
                                "role": "model",
                                "parts": [{"text": part.text}]
                            })
                            return part.text
            
            return "I processed your request successfully."
        except Exception as e:
            print(f"⚠️  Warning: Error extracting response text: {e}")
            return "I completed the operation, but couldn't generate a response message."
    
    async def run(self):
        """Main interactive loop."""
        print("=" * 60)
        print("🚀 Dynamic Notion AI Assistant (google.genai)")
        print("=" * 60)
        print("✨ I can work with ALL databases in your workspace!")
        print("📚 Just mention the database name (e.g., 'Class Notes', 'Tasks', 'Recipes')")
        print("🔍 I'll automatically find and operate on them")
        print("Type 'exit' or 'quit' to end the session.\n")
        
        try:
            # Connect to Notion MCP server
            async with await self.connect_to_notion() as (read, write):
                async with ClientSession(read, write) as session:
                    self.session = session
                    await session.initialize()
                    print("✅ Connected to Notion\n")
                    
                    # Initialize Gemini with auto-fetched tools
                    await self.initialize_gemini()
                    
                    # Interactive loop
                    while True:
                        try:
                            user_input = input("You: ").strip()
                            
                            if not user_input:
                                continue
                            
                            if user_input.lower() in ['exit', 'quit', 'bye']:
                                print("\n👋 Goodbye!")
                                break
                            
                            # Process the input
                            response = await self.process_user_input(user_input)
                            print(f"\n🤖 Assistant: {response}\n")
                            
                        except KeyboardInterrupt:
                            print("\n\n👋 Goodbye!")
                            break
                        except Exception as e:
                            print(f"\n❌ Error: {e}\n")
                            import traceback
                            traceback.print_exc()
                            
        except Exception as e:
            print(f"\n❌ Failed to start assistant: {e}")
            import traceback
            traceback.print_exc()


async def main():
    """Run the dynamic Notion assistant - no hardcoded IDs needed!"""
    assistant = NotionAss()  # No default parent needed - works with all databases!
    await assistant.run()

if __name__ == "__main__":
    asyncio.run(main())