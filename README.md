# Notion AI Assistant 🤖

AI-powered Notion assistant using MCP (Model Context Protocol) and Gemini LLM.

## 🚀 Quick Setup

### Prerequisites
- Python 3.9+
- Node.js (for Notion MCP server)
- Notion account
- Gemini API key 

### Installation

```bash
# Install dependencies
pip install -r requirements.txt

# Install Notion MCP server
npm install -g @modelcontextprotocol/server-notion
```

### Configuration

1. **Get Notion API Key:**
   - Visit https://www.notion.so/my-integrations
   - Create new integration → Copy token
   - Connect integration to your Notion pages

2. **Get Gemini API Key:**
   - Visit https://aistudio.google.com/app/apikey
   - Create API key

3. **Create `.env` file:**
```bash
NOTION_API_KEY=
GEMINI_API_KEY=
```

### Run

```bash
python Main.py
```

## 📚 Resources

- [MCP Documentation](https://modelcontextprotocol.io)
- [Notion API](https://developers.notion.com)
- [Gemini API](https://ai.google.dev/)
