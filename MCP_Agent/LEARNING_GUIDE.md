# Notion AI Assistant - Learning Guide

This guide provides all the documentation and resources you need to understand and extend the Notion AI Assistant code.

## 📚 Core Technologies Documentation

### 1. Model Context Protocol (MCP)

**Official Documentation:**
- [MCP Official Documentation](https://modelcontextprotocol.io/introduction)
- [MCP Specification](https://spec.modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)

**Key Concepts:**
- MCP enables AI models to securely connect to external data sources and tools
- Uses client-server architecture with stdio communication
- Supports tools, resources, and prompts

**Useful Resources:**
- [MCP Quickstart Guide](https://modelcontextprotocol.io/quickstart)
- [Building MCP Servers](https://modelcontextprotocol.io/docs/concepts/servers)
- [Building MCP Clients](https://modelcontextprotocol.io/docs/concepts/clients)

---

### 2. Notion MCP Server

**Official Repository:**
- [Notion MCP Server - GitHub](https://github.com/notionhq/notion-mcp-server)
- [Notion MCP Server - NPM Package](https://www.npmjs.com/package/@notionhq/notion-mcp-server)

**Available Tools in Notion MCP:**
```
API-post-page          - Create a page
API-patch-page         - Update page properties
API-retrieve-a-page    - Get page details
API-get-block-children - Get page content blocks
API-patch-block-children - Add/modify content blocks
API-post-search        - Search pages
API-delete-a-block     - Delete blocks
```

**Notion API Documentation:**
- [Notion API Reference](https://developers.notion.com/reference/intro)
- [Create a Page](https://developers.notion.com/reference/post-page)
- [Update Page Properties](https://developers.notion.com/reference/patch-page)
- [Retrieve Block Children](https://developers.notion.com/reference/get-block-children)
- [Append Block Children](https://developers.notion.com/reference/patch-block-children) ⭐ **For adding text to pages**

**Key Notion Concepts:**
- [Block Object](https://developers.notion.com/reference/block)
- [Page Object](https://developers.notion.com/reference/page)
- [Rich Text Object](https://developers.notion.com/reference/rich-text)

---

### 3. Google Gemini API

**Official Documentation:**
- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Google AI Python SDK](https://github.com/google-gemini/generative-ai-python)
- [Function Calling Guide](https://ai.google.dev/gemini-api/docs/function-calling) ⭐ **Core to this project**

**Migration Notice:**
- The `google.generativeai` package is deprecated
- **New package:** `google-genai` 
- [Migration Guide](https://github.com/google-gemini/deprecated-generative-ai-python)

**Key Concepts:**
- Function calling allows Gemini to call external tools
- Tools are defined as function declarations with parameters
- Responses can trigger function calls that you execute and return results

**Useful Guides:**
- [Function Calling Tutorial](https://ai.google.dev/gemini-api/docs/function-calling/tutorial)
- [System Instructions](https://ai.google.dev/gemini-api/docs/system-instructions)
- [Safety Settings](https://ai.google.dev/gemini-api/docs/safety-settings)

---

## 🎯 How to Add Text to Notion Pages

Currently, the assistant can only update titles. To add text content to pages, you need to use the `API-patch-block-children` tool.

### Example: Adding a Paragraph to a Page

```python
# In the execute_tool method, add this case:
elif function_name == "add_content_to_page":
    # Create a paragraph block
    children = [{
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [{
                "type": "text",
                "text": {
                    "content": arguments["content"]
                }
            }]
        }
    }]
    
    result = await self.session.call_tool(
        "API-patch-block-children",
        arguments={
            "block_id": arguments["page_id"],
            "children": children
        }
    )
```

### Notion Block Types

You can add different types of blocks:
- **Paragraph:** Regular text
- **Heading 1, 2, 3:** Headers
- **Bulleted list:** Bullet points
- **Numbered list:** Ordered lists
- **To-do:** Checkboxes
- **Code:** Code blocks
- **Quote:** Block quotes

**Reference:**
- [Block Type Objects](https://developers.notion.com/reference/block#block-type-object)
- [Paragraph Block](https://developers.notion.com/reference/block#paragraph)
- [Heading Blocks](https://developers.notion.com/reference/block#headings)
- [List Blocks](https://developers.notion.com/reference/block#bulleted-list-item)

---

## 🔧 Code Structure Overview

### Current Architecture

```
notion_assistant.py
├── NotionAssistant class
│   ├── __init__() - Initialize with API keys and config
│   ├── connect_to_notion() - Connect to Notion MCP server
│   ├── initialize_gemini() - Set up Gemini with function calling
│   ├── execute_tool() - Execute Notion operations
│   ├── process_user_input() - Handle LLM conversation + tool calls
│   └── run() - Main interactive loop
```

### Key Files
- `notion_assistant.py` - Main LLM-powered assistant
- `client.py` - Basic Notion MCP connection test
- `.env` - API keys and configuration
- `config/llm_config.json` - LLM settings

---

## 📖 Step-by-Step Learning Path

### 1. Understanding MCP Basics
Start here to understand how MCP works:
1. [MCP Introduction](https://modelcontextprotocol.io/introduction)
2. [Core Architecture](https://modelcontextprotocol.io/docs/concepts/architecture)
3. [MCP Tools](https://modelcontextprotocol.io/docs/concepts/tools)

### 2. Notion API Fundamentals
Learn Notion's data model:
1. [Notion API Introduction](https://developers.notion.com/docs/getting-started)
2. [Working with Pages](https://developers.notion.com/docs/working-with-pages)
3. [Working with Blocks](https://developers.notion.com/docs/working-with-page-content) ⭐ **For adding content**
4. [Working with Databases](https://developers.notion.com/docs/working-with-databases)

### 3. Gemini Function Calling
Understand how the LLM calls tools:
1. [Function Calling Overview](https://ai.google.dev/gemini-api/docs/function-calling)
2. [Function Calling Tutorial](https://ai.google.dev/gemini-api/docs/function-calling/tutorial)
3. [Best Practices](https://ai.google.dev/gemini-api/docs/function-calling/best-practices)

### 4. Hands-On Practice

**Easy Tasks:**
- ✅ Add a new Gemini tool (e.g., `list_pages`)
- ✅ Change the LLM's temperature/behavior
- ✅ Add logging for debugging

**Medium Tasks:**
- 🔨 Add the ability to append text to pages
- 🔨 Support different block types (headings, lists)
- 🔨 Add search functionality

**Advanced Tasks:**
- 🚀 Support Notion databases
- 🚀 Add database querying
- 🚀 Implement conversation memory
- 🚀 Add rich text formatting (bold, italic, links)

---

## 🛠️ Quick Reference: Adding Content to Pages

### Function Declaration for Gemini

Add this to the `tools` array in `initialize_gemini()`:

```python
{
    "name": "add_content_to_page",
    "description": "Add text content to a Notion page as a new paragraph block.",
    "parameters": {
        "type": "object",
        "properties": {
            "page_id": {
                "type": "string",
                "description": "The ID of the page to add content to"
            },
            "content": {
                "type": "string",
                "description": "The text content to add"
            }
        },
        "required": ["page_id", "content"]
    }
}
```

### Tool Execution Code

Add this case to `execute_tool()`:

```python
elif function_name == "add_content_to_page":
    children = [{
        "object": "block",
        "type": "paragraph",
        "paragraph": {
            "rich_text": [{
                "type": "text",
                "text": {"content": arguments["content"]}
            }]
        }
    }]
    
    result = await self.session.call_tool(
        "API-patch-block-children",
        arguments={
            "block_id": arguments["page_id"],
            "children": children
        }
    )
```

---

## 🔗 Additional Resources

### Community & Support
- [Notion Developers Discord](https://discord.gg/notiondevs)
- [MCP Discord](https://discord.gg/modelcontextprotocol)
- [Google AI Discord](https://discord.gg/googleai)

### Example Projects
- [MCP Examples Repository](https://github.com/modelcontextprotocol/servers)
- [Notion API Examples](https://github.com/makenotion/notion-sdk-js/tree/main/examples)

### Tools & Libraries
- [Notion Python SDK](https://github.com/ramnes/notion-sdk-py) - Alternative to MCP
- [MCP Inspector](https://modelcontextprotocol.io/docs/tools/inspector) - Debug MCP servers

---

## 📝 Notes

- The Notion MCP server is a wrapper around the official Notion API
- All Notion operations require the page/database to be shared with your integration
- Gemini function calling is synchronous - it waits for tool results before continuing
- MCP uses stdio (stdin/stdout) for client-server communication

**Happy Learning! 🚀**
