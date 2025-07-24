<p align = "center" draggable=”false” ><img src="https://github.com/AI-Maker-Space/LLM-Dev-101/assets/37101144/d1343317-fa2f-41e1-8af1-1dbb18399719" 
     width="200px"
     height="auto"/>
</p>

## <h1 align="center" id="heading">Session 5: Our First Agent with LangGraph</h1>

| 🤓 Pre-work | 📰 Session Sheet | ⏺️ Recording     | 🖼️ Slides        | 👨‍💻 Repo         | 📝 Homework      | 📁 Feedback       |
|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|
| [Session 5: Pre-Work](https://www.notion.so/Session-5-Agents-21dcd547af3d801280a6eb64c638b438?source=copy_link#21dcd547af3d81f99ab1fc47bd985f58)| [Session 5: Agents](https://www.notion.so/Session-5-Agents-21dcd547af3d801280a6eb64c638b438) | [Recording!](https://us02web.zoom.us/rec/share/FdGaKx3GgN3DKK6-E7X4qiRjKFqbJXlyv6BRlXjDLwOFJAwCcGMSBHRjhwVO5jOj.9Jlld_-bkFLNJ0ll)  (.$bq?mJ7) | [Session 5 Slides](https://www.canva.com/design/DAGsm6s70T0/L0ZR8DzmJLWeGetP5DcCTg/edit?utm_content=DAGsm6s70T0&utm_campaign=designshare&utm_medium=link2&utm_source=sharebutton) | You are here! | [Session 5 Assignment: Agents](https://forms.gle/6roSZPAk2c6HDSx67) | [AIE7 Feedback 7/8](https://forms.gle/m4pdbdyBKj1CP5cQ9)



In today's assignment, we'll be creating an Agentic LangChain RAG Application.

- 🤝 Breakout Room #1:
  1. Install required libraries
  2. Set Environment Variables
  3. Creating our Tool Belt
  4. Creating Our State
  5. Creating and Compiling A Graph!
  
- 🤝 Breakout Room #2:
  - Part 1: LangSmith Evaluator:
    1. Creating an Evaluation Dataset
    2. Adding Evaluators
  - Part 2:
    3. Adding Helpfulness Check and "Loop" Limits
    4. LangGraph for the "Patterns" of GenAI

### Advanced Build

You are tasked to create an agent with 3 tools that can research a specific domain of your choice.

You must deploy the resultant agent with a React (or Custom) frontend.

## Ship 🚢

The completed notebook!

### Deliverables

- A short Loom of the notebook, and a 1min. walkthrough of the application in full

## Share 🚀

Make a social media post about your final application!

### Deliverables

- Make a post on any social media platform about what you built!

Here's a template to get you started:

```
🚀 Exciting News! 🚀

I am thrilled to announce that I have just built and shipped an Agentic Retrieval Augmented Generation Application with LangChain! 🎉🤖

🔍 Three Key Takeaways:
1️⃣ 
2️⃣ 
3️⃣ 

Let's continue pushing the boundaries of what's possible in the world of AI and question-answering. Here's to many more innovations! 🚀
Shout out to @AIMakerspace !

#LangChain #QuestionAnswering #RetrievalAugmented #Innovation #AI #TechMilestone

Feel free to reach out if you're curious or would like to collaborate on similar projects! 🤝🔥
```

## Submitting Your Homework

### Main Homework Assignment

Follow these steps to prepare and submit your homework assignment:
1. Create a branch of your `AIE7` repo to track your changes. Example command: `git checkout -b s05-assignment`
2. Respond to the activities and questions in the `Introduction_to_LangGraph_for_Agents_Assignment_Version.ipynb` notebook:
    + Edit the markdown cells of the activities and questions then enter your responses
    + NOTE: Remember to create a header (example: `##### ✅ Answer:`) to help the grader find your responses
3. Commit, and push your completed notebook to your `origin` repository. _NOTE: Do not merge it into your main branch._
4. Make sure to include all of the following on your Homework Submission Form:
    + The GitHub URL to the completed notebook _on your assignment branch (not main)_
    + The URL to your Loom Video
    + Your Three lessons learned/not yet learned
    + The URLs to any social media posts (LinkedIn, X, Discord, etc.) ⬅️ _easy Extra Credit points!_

### Advanced Build
In addition to the above, include on your homework submission form the URLs to your Advanced Build's:
+ GitHub Repo
+ Production Deployment

# 🏦 Investment Research Assistant

A production-ready investment analysis agent built with **LangGraph** following best practices from the LangGraph notebook. This assistant provides comprehensive stock analysis using real-time financial data, market news, and intelligent evaluation mechanisms.

## ✨ Features

### 🔧 **LangGraph Best Practices Implementation**
- Strategic dual-source intelligence system (see `TOOL_STRATEGY.md` for detailed approach)
- **Helpfulness Evaluation**: Automatically retries analysis if output is insufficient
- **Cycle Limits**: Prevents infinite loops with configurable message limits  
- **Conditional Edges**: Intelligent workflow routing based on analysis quality
- **State Management**: Enhanced `AgentState` with investment-specific context tracking

### 📊 **Investment Analysis Capabilities**
- **Real-time Stock Data**: Current prices, volume, market cap, financial ratios
- **Fundamental Analysis**: P/E ratios, debt-to-equity, growth metrics, valuation
- **Market Sentiment**: Current news, analyst opinions, market context
- **Actionable Insights**: Clear buy/sell/hold recommendations with reasoning

### 🔍 **LangSmith Evaluation**
- **Custom Evaluators**: Investment-specific quality metrics
- **Comprehensive Testing**: 8-question evaluation dataset
- **Quality Metrics**: Comprehensiveness, Financial Accuracy, Actionable Insights

## 🚀 Quick Start

### 1. Installation

```bash
# Using uv (recommended - fast, modern Python package manager)
uv sync

# Or install uv first if you don't have it:
# curl -LsSf https://astral.sh/uv/install.sh | sh
# uv sync

# Alternative: Using pip (traditional method)
# pip install -r requirements.txt
```

### 2. Environment Setup

```python
from investment_research_assistant import setup_environment

# Configure API keys interactively
setup_environment()
```

**Required API Keys:**
- **OpenAI API Key**: For LLM analysis
- **Tavily API Key**: For company sentiment and market research
- **LangSmith API Key**: For evaluation and tracing

### 3. Gmail Setup (Optional - for real email sending)

1. **Enable Gmail API**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing project  
   - Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop application)
   - Download `credentials.json` file to project directory

2. **First Run Authorization**:
   - On first use, you'll be prompted to authorize Gmail access
   - Grant necessary permissions for sending emails

💡 **Without Gmail setup**: The assistant will use simulation mode for email functionality.

### 4. Run Analysis

```bash
# Interactive session (with real Gmail integration)
uv run python investment_research_assistant.py interactive

# Demo examples  
uv run python investment_research_assistant.py demo

# Run evaluation
uv run python investment_research_assistant.py eval

# Alternative: Activate environment first
uv shell
python investment_research_assistant.py interactive
```

## 📈 Usage Examples

### **Basic Stock Analysis**
```python
import asyncio
from investment_research_assistant import run_investment_analysis

# Comprehensive analysis
result = asyncio.run(run_investment_analysis(
    "Analyze Tesla (TSLA) stock and provide investment recommendation",
    user_email="investor@example.com"
))
```

### **Quick Data Check**
```python
from investment_research_assistant import run_quick_stock_analysis

# Quick financial metrics
stock_data, ratios = run_quick_stock_analysis("AAPL")
```

### **Custom Workflow**
```python
from investment_research_assistant import create_investment_research_graph

# Create and use the LangGraph directly
graph = create_investment_research_graph()
state = {
    "messages": [HumanMessage(content="Analyze Microsoft stock")],
    "stock_symbol": "",
    "research_data": {},
    "analysis_complete": False,
    "user_email": ""
}

result = graph.invoke(state)
```

## 🔄 Workflow Architecture

```mermaid
graph TD
    A[User Query] --> B[Investment Agent]
    B --> C{Analysis Quality Check}
    C -->|Need Tools| D[Execute Tools]
    C -->|Insufficient| E[Continue Research]
    C -->|Complete| F[End]
    D --> G[Tool Results]
    G --> B
    E --> B
    
    D --> H[Stock Data Tool]
    D --> I[Financial Ratios Tool]
    D --> J[Web Search Tool]
    D --> K[Email Tool]
```

### **Enhanced Conditional Logic**
1. **Tool Calls**: Execute financial data retrieval
2. **Cycle Limit**: Maximum 15 messages to prevent infinite loops
3. **Helpfulness Check**: LLM evaluates analysis completeness
4. **Continue Research**: Provides specific guidance for deeper analysis

## 🛠 **Tools Included**

| Tool | Purpose | Example Usage |
|------|---------|---------------|
| `get_stock_data` | Real-time stock metrics | Price, volume, market cap |
| `get_financial_ratios` | Fundamental analysis | P/E, debt ratios, growth |
| `yahoo_finance_news` | **Financial and stock data** | **Earnings reports, stock news, financial developments** |
| `tavily_search_results` | **General company sentiment** | **Public perception, brand reputation, non-financial news** |
| **Gmail Toolkit** | **Real email integration** | **Draft, send, search emails** |
| └ `GmailCreateDraft` | Create email drafts | Draft investment reports |
| └ `GmailSendMessage` | Send emails directly | Email analysis to recipients |
| └ `GmailSearch` | Search Gmail | Find previous communications |

## 📊 **Evaluation Framework**

### **Custom Evaluators**
- **Investment Comprehensiveness**: Checks analysis depth and required terms
- **Financial Accuracy**: Validates presence of actual financial data
- **Actionable Insights**: Measures clear recommendations and reasoning

### **Evaluation Dataset**
8 comprehensive investment questions covering:
- Individual stock analysis (Tesla, Apple, Microsoft)
- Valuation questions (NVIDIA overvaluation)
- Comparative analysis (Amazon vs peers)
- Sector-specific analysis (Google AI developments)

### **Run Evaluation**
```python
from investment_research_assistant import run_investment_evaluation

# Run comprehensive evaluation
results = run_investment_evaluation()
```

## 🎯 **Best Practices Implemented**

### **From LangGraph Notebook:**
✅ **Proper State Management**: `TypedDict` with `add_messages`  
✅ **Helpfulness Evaluation**: LLM judges analysis quality  
✅ **Cycle Limits**: Prevents infinite loops  
✅ **Conditional Edges**: Smart workflow routing  
✅ **LangSmith Integration**: Comprehensive evaluation  
✅ **Tool Error Handling**: Graceful failure management  
✅ **Streaming Support**: Real-time updates  

### **Investment-Specific Enhancements:**
✅ **Financial Data Validation**: Ensures real data usage  
✅ **Multi-tool Coordination**: Combines financial + market data  
✅ **Domain-specific Prompting**: Investment analysis expertise  
✅ **Quality Metrics**: Investment-focused evaluation  

## 🔧 **Configuration**

### **Environment Variables**
```bash
OPENAI_API_KEY=your_openai_key
TAVILY_API_KEY=your_tavily_key  
LANGCHAIN_API_KEY=your_langsmith_key
LANGCHAIN_TRACING_V2=true
LANGCHAIN_PROJECT=Investment-Research-Assistant
```

### **Gmail Integration Files**
```bash
credentials.json    # OAuth 2.0 credentials from Google Cloud Console
token.json         # Auto-generated after first Gmail authorization
```

### **Model Configuration**
```python
# In investment_research_assistant.py
model = ChatOpenAI(
    model="gpt-4-turbo-preview",  # Adjust model as needed
    temperature=0                 # Deterministic for financial analysis
)
```

## 🎮 **Interactive Commands**

When running `uv run python investment_research_assistant.py interactive`:

- **Investment Queries**: "Analyze Apple stock and email me the report", "Should I buy Tesla?"
- **Email Integration**: "Email the Tesla analysis to investor@company.com"
- **`demo`**: Run preset examples
- **`eval`**: Execute LangSmith evaluation  
- **`exit`**: Quit session

### **Sample Queries with Gmail**
```
"Analyze Microsoft stock and email a detailed report to john@company.com"
"Research Amazon's latest earnings and send the analysis to my investment team"
"Create an email draft about Tesla's performance for my portfolio manager"
```

## ⚠️ **Important Notes**

- **Not Financial Advice**: This tool is for educational/research purposes
- **Data Accuracy**: Financial data is from yfinance (may have delays)
- **API Costs**: Monitor OpenAI, Tavily, and Gmail API usage
- **Rate Limits**: Respect API rate limits in production
- **Gmail Privacy**: Emails are sent using your authenticated Gmail account
- **OAuth Security**: credentials.json contains OAuth secrets - keep secure

## 🔍 **Troubleshooting**

### **General Issues**
```python
# Validate environment (checks all dependencies and Gmail setup)
from investment_research_assistant import validate_environment
validate_environment()

# Test financial tools individually
from investment_research_assistant import run_quick_stock_analysis
run_quick_stock_analysis("AAPL")
```

### **Gmail Integration Issues**
```bash
# Missing credentials.json
# Download from Google Cloud Console > APIs & Services > Credentials

# Gmail authorization issues  
# Delete token.json and re-run to re-authorize

# Gmail permission errors
# Ensure your Google account has necessary permissions
# Check OAuth consent screen settings in Google Cloud Console
```

### **uv Installation Issues**
```bash
# Install uv (modern Python package manager)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Sync dependencies
uv sync

# Activate virtual environment
uv shell
```

## 📚 **References**

- **LangGraph Documentation**: [langchain-ai.github.io/langgraph](https://langchain-ai.github.io/langgraph/)
- **LangSmith Evaluation**: [docs.smith.langchain.com](https://docs.smith.langchain.com/)
- **Notebook Source**: `Introduction_to_LangGraph_for_Agents_Assignment_Version.ipynb`

---

**Built with ❤️ using LangGraph best practices for production-ready AI agents**
