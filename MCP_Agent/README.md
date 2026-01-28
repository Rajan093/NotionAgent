# MCP Learning Project 🚀

Learn Model Context Protocol (MCP) by building a minimal host that orchestrates LLM and Notion MCP tools.

## 🎯 Project Goal

Build a basic MCP Host that:
- Uses an LLM to understand user requests
- Decides when to use Notion MCP tools
- Executes tool calls via MCP protocol
- Returns natural language responses

## 📁 Project Structure

```
mcp-learning/
├── src/
│   ├── host/          # Host orchestrator + LLM integration
│   ├── client/        # MCP protocol client
│   └── utils/         # Helper utilities
├── examples/          # Example scripts for testing
├── config/            # Configuration files
└── tests/             # Test suite
```

## 🛠️ Prerequisites

1. **Python 3.9+**
2. **Node.js** (for Notion MCP server)
3. **Notion Account** (free)
4. **LLM API Access** (Gemini/OpenAI/Claude)

---

## 📋 Setup Instructions

### Step 1: Clone and Navigate

```bash
cd /Users/apple/Documents/mcp-learning
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Install Notion MCP Server

```bash
# This will be used by our MCP client
npm install -g @modelcontextprotocol/server-notion
```

---

## 🔑 API Setup Guide

### 1️⃣ Notion API Setup

1. **Go to Notion Integrations:**
   - Visit: https://www.notion.so/my-integrations
   - Click "New integration"

2. **Create Integration:**
   - Name: `MCP Learning Bot`
   - Workspace: Select your workspace
   - Click "Submit"

3. **Copy Integration Token:**
   - Copy the "Internal Integration Token"
   - Save it (you'll need it for `.env`)

4. **Connect Pages to Integration:**
   - Open any Notion page you want to access
   - Click "..." (three dots) → "Connections"
   - Search for "MCP Learning Bot" and add it
   - **Important:** Repeat for every page/database you want to access

### 2️⃣ Gemini API Setup (Recommended - Free)

1. **Get API Key:**
   - Visit: https://aistudio.google.com/app/apikey
   - Click "Create API Key"
   - Copy the key

2. **Free Tier:**
   - 15 requests per minute
   - 1 million tokens per minute
   - No credit card required

### 3️⃣ Alternative: OpenAI Setup

1. **Get API Key:**
   - Visit: https://platform.openai.com/api-keys
   - Create new secret key
   - **Note:** Requires payment

### 4️⃣ Alternative: Anthropic Claude Setup

1. **Get API Key:**
   - Visit: https://console.anthropic.com/
   - Create API key
   - **Note:** Requires payment

---

## ⚙️ Configuration

### 1. Create `.env` file

```bash
cp .env.example .env
```

### 2. Edit `.env` with your API keys:

```bash
# Required: Notion
NOTION_API_KEY=secret_xxxxxxxxxxxxx

# Required: Choose ONE LLM provider
GEMINI_API_KEY=AIzaSy...  # Recommended for free tier

# LLM Configuration
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.0-flash-exp
```

---

## 🚀 Quick Start

### Test the setup:

```bash
python src/main.py
```

### Run examples:

```bash
# Fetch a Notion page
python examples/notion_fetch.py

# Create a Notion page
python examples/notion_create.py

# Update a Notion page
python examples/notion_update.py
```

---

## 🧪 Example Use Cases

1. **"Fetch this Notion page: [URL]"**
   - LLM decides to use `notion-fetch` tool
   - Returns page content

2. **"Create a meeting notes page"**
   - LLM uses `notion-create-pages` tool
   - Creates new page in Notion

3. **"Update status to Complete on [URL]"**
   - LLM uses `notion-update-page` tool
   - Updates the page

---

## 📚 What You'll Learn

✅ **MCP Architecture:**
- Server (Notion's tools)
- Client (your protocol implementation)
- Host (your orchestrator)

✅ **Tool Calling:**
- LLM decides when to use tools
- JSON-RPC format
- Tool execution flow

✅ **LLM Integration:**
- System prompts for tool selection
- Parsing tool calls from LLM output
- Converting results to natural language

---

## 🔧 Troubleshooting

### Issue: "Notion API error"
- ✅ Check your `NOTION_API_KEY` in `.env`
- ✅ Ensure page is connected to your integration
- ✅ Page URL is correct

### Issue: "LLM API error"
- ✅ Verify API key is correct
- ✅ Check you have API credits (if using paid)
- ✅ Verify model name is correct

### Issue: "Module not found"
- ✅ Activate virtual environment: `source venv/bin/activate`
- ✅ Install requirements: `pip install -r requirements.txt`

---

## 📖 Next Steps

1. ✅ Complete setup (API keys, virtual env)
2. ✅ Run examples to test each tool
3. ✅ Understand the code flow
4. ✅ Modify system prompts
5. ✅ Add your own use cases

---

## 📞 Resources

- **MCP Documentation:** https://modelcontextprotocol.io
- **Notion API:** https://developers.notion.com
- **Gemini API:** https://ai.google.dev/

---

**Happy Learning! 🎉**
