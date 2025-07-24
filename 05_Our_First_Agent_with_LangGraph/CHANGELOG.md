# Changelog

All notable changes to the Investment Research Assistant project will be documented in this file.

## [1.1.0] - 2025-01-27

### 🎉 Enhanced Dual-Source Financial Intelligence System

### ✨ Major Enhancements
- **Dual Intelligence Sources**: Strategic integration of YahooFinanceNewsTool + TavilySearchResults
  - Yahoo Finance News for financial and stock data: earnings, financial developments, stock news
  - Tavily Search for general company sentiment: public perception, brand reputation, non-financial news
  - Clear strategic division for comprehensive investment analysis
  - Enhanced system prompt with specific tool usage guidelines

- **Targeted Email Integration**: All reports automatically sent to shah.khubi@gmail.com
  - Streamlined workflow for consistent executive reporting
  - Professional report formatting with Executive Summary structure
  - Comprehensive analysis combining quantitative data and qualitative sentiment

### 🔧 Technical Improvements
- **Enhanced System Prompt**: Detailed tool usage strategy for optimal intelligence gathering
- **Comprehensive Analysis Framework**: Multi-source data integration for superior insights
- **Professional Report Structure**: Executive Summary, Financial Analysis, Market Sentiment, Investment Recommendation

### 📦 Tool Stack
- **YahooFinanceNewsTool**: Stock-specific financial news (no API key required)
- **TavilySearchResults**: Market research and sentiment analysis 
- **Financial Data Tools**: Real-time metrics and fundamental analysis
- **Gmail Integration**: Direct executive reporting with OAuth2 security

### 🎯 Usage Examples
```bash
"Analyze Tesla - get financial data and general company sentiment, then email report"
"Research Microsoft earnings plus public perception around the company"
"Is Apple overvalued? Include financial data and general market sentiment"
```

## [1.0.0] - 2025-01-27

### 🎉 Major Release - Production-Ready Investment Research Assistant

### ✨ Added
- **Real Gmail Integration**: Replaced simulated email with LangChain Gmail Toolkit
  - OAuth 2.0 authentication for secure Gmail access
  - Real email sending, drafting, and searching capabilities
  - Automatic fallback to simulation mode if Gmail not configured
  - Support for GmailCreateDraft, GmailSendMessage, and GmailSearch tools

- **Modern Package Management**: Migrated from pip to uv
  - Created comprehensive `pyproject.toml` with all dependencies
  - Support for optional dependencies (dev, visualization)
  - Faster installation and better dependency resolution
  - Cross-platform compatibility (Python 3.9+)

- **Enhanced Documentation**:
  - Step-by-step Gmail API setup instructions
  - uv installation and usage guide
  - Troubleshooting section for common issues
  - Sample queries demonstrating Gmail integration

### 🔧 Technical Improvements
- **Gmail Toolkit Integration**:
  - `setup_gmail_tools()` function with error handling
  - Credential management with `get_gmail_credentials()`
  - API resource building with proper scopes
  - Graceful degradation to simulation mode

- **Environment Validation**:
  - Enhanced `validate_environment()` with Gmail credential checking
  - Better error messages and setup guidance
  - Comprehensive package import validation

- **Tool Belt Enhancement**:
  - Dynamic Gmail tool loading and integration
  - Support for multiple Gmail tools in workflow
  - Proper tool unpacking in LangGraph nodes

### 📦 Dependencies
- **Added**: `langchain-google-community[gmail]` for Gmail integration
- **Added**: Google API dependencies (google-auth, google-auth-oauthlib, etc.)
- **Added**: `pyproject.toml` with modern Python packaging standards
- **Removed**: `requirements.txt` (replaced by pyproject.toml)

### 🏗️ LangGraph Best Practices
- **Maintained**: All notebook best practices from original implementation
- **Enhanced**: Tool error handling and fallback mechanisms
- **Improved**: State management with Gmail context tracking
- **Extended**: Evaluation framework for email integration testing

### 🚀 Usage
```bash
# Modern installation
uv sync

# Interactive mode with Gmail
uv run python investment_research_assistant.py interactive

# Sample query with email
"Analyze Tesla stock and email the report to investor@company.com"
```

### 📧 Gmail Features
- **Send Emails**: Direct integration with Gmail API for sending investment reports
- **Create Drafts**: Draft emails for review before sending
- **Search Gmail**: Find previous investment communications
- **OAuth Security**: Secure authentication with Google's OAuth 2.0

### 🔒 Security
- OAuth 2.0 flow for secure Gmail access
- Credential file management (credentials.json, token.json)
- Scope-limited API access for Gmail operations
- Best practices for API key management

### 📝 Documentation Updates
- Gmail setup guide with Google Cloud Console instructions
- uv package manager migration guide
- Enhanced troubleshooting section
- Production deployment considerations

---

## Previous Versions

### [0.1.0] - 2025-01-26
- Initial implementation following LangGraph notebook best practices
- Simulated email functionality
- Basic financial analysis tools
- LangSmith evaluation framework 