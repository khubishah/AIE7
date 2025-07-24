# 🚀 Quick Start Guide

Get your Investment Research Assistant running in 5 minutes!

## Prerequisites
- Python 3.9+ installed
- OpenAI API key ([get one here](https://platform.openai.com/api-keys))
- Tavily API key ([free at tavily.com](https://tavily.com/)) for market research
- LangSmith API key ([sign up here](https://smith.langchain.com/))

## Step 1: Install uv (Modern Package Manager)
```bash
# Install uv - fast, modern Python package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or on Windows:
# powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

## Step 2: Clone and Setup Project
```bash
# Download the project files to your directory
# Then install dependencies
uv sync
```

## Step 3: Configure Environment
```bash
# Run interactive setup
uv run python -c "from investment_research_assistant import setup_environment; setup_environment()"
```

You'll be prompted for:
- OpenAI API Key
- Tavily API Key  
- LangSmith API Key

## Step 4: Optional Gmail Setup (for real emails)
1. **Enable Gmail API**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create/select project → Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop app)
   - Download as `credentials.json` in project folder

2. **Skip for now**: Without Gmail setup, emails will be simulated

## Step 5: Start Using! 🎉
```bash
# Interactive mode
uv run python investment_research_assistant.py interactive

# Try these sample queries:
"Analyze Apple stock performance and email comprehensive report"
"Should I invest in Tesla? Include both financial news and market sentiment analysis"
"Research Microsoft - get earnings news, analyst opinions, and email full analysis"
```

## Demo Examples
```bash
# Run preset examples
uv run python investment_research_assistant.py demo

# Run evaluation suite
uv run python investment_research_assistant.py eval
```

## What You Get

### 📊 **Financial Analysis**
- Real-time stock data (Yahoo Finance)
- P/E ratios, debt analysis, growth metrics
- **Dual intelligence sources**: Yahoo Finance (financial data) + Tavily (general sentiment)
- Financial data combined with public perception analysis

### 📧 **Email Integration**
- **With Gmail**: Real emails sent to recipients
- **Without Gmail**: Simulation mode for testing

### 🤖 **LangGraph Intelligence**
- Helpfulness evaluation (retries insufficient analysis)
- Cycle limits (prevents infinite loops)
- Multi-tool coordination
- LangSmith evaluation and tracing

### 💻 **Sample Queries**
```
"Analyze Tesla (TSLA) - get financial data and general company sentiment, then email report"
"Compare Apple vs Microsoft with earnings data and public perception analysis"
"Is NVIDIA overvalued? Include financial data and general market sentiment"
"Research Amazon's latest earnings plus public sentiment around the company"
```

**📧 Note**: All analysis reports are automatically emailed to **shah.khubi@gmail.com**

## Troubleshooting

### Environment Issues
```bash
# Validate everything is working
uv run python -c "from investment_research_assistant import validate_environment; validate_environment()"
```

### Gmail Issues
```bash
# Re-authorize Gmail (delete token.json and retry)
rm token.json
uv run python investment_research_assistant.py demo
```

### Package Issues
```bash
# Reinstall dependencies
uv sync --reinstall
```

## Next Steps
- Check `README.md` for comprehensive documentation
- Review `Investment_Research_Demo.ipynb` for Jupyter examples
- Explore `CHANGELOG.md` for latest features
- Customize tools and evaluations for your use case

---

**🎯 Ready to analyze investments like a pro!**

For support and advanced usage, see the full documentation in `README.md`. 