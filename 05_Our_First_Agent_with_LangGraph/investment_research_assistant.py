"""
Investment Research Assistant - LangGraph Implementation
Following best practices from LangGraph notebook for production-ready agent
"""

import os
import getpass
from uuid import uuid4
from typing import TypedDict, Annotated, List, Dict, Any
from datetime import datetime, timedelta
import json
from dotenv import load_dotenv

# Core LangGraph and LangChain imports
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# Tools imports
from langchain_community.tools.yahoo_finance_news import YahooFinanceNewsTool
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_google_community import GmailToolkit
from langchain_google_community.gmail.utils import (
    build_resource_service,
    get_gmail_credentials,
)
import yfinance as yf
from langchain_core.tools import tool

# Evaluation imports
from langsmith import Client
from langsmith.evaluation import EvaluationResult, run_evaluator

# load environment variables
load_dotenv()

# Environment setup following notebook pattern
def setup_environment():
    """Setup environment variables following notebook best practices"""
    
    # OpenAI API Key
    if "OPENAI_API_KEY" not in os.environ:
        os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")
    
    # Tavily API Key for company sentiment research
    if "TAVILY_API_KEY" not in os.environ:
        os.environ["TAVILY_API_KEY"] = os.getenv("TAVILY_API_KEY")
    
    # Note: YahooFinanceNewsTool doesn't require an API key
    
    # LangSmith setup for evaluation
    os.environ["LANGCHAIN_TRACING_V2"] = "true"
    os.environ["LANGCHAIN_PROJECT"] = f"Investment-Research-Assistant-{uuid4().hex[0:8]}"
    if "LANGCHAIN_API_KEY" not in os.environ:
        os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
    
    # Gmail setup instructions
    print("\n📧 Gmail Integration Setup:")
    print("1. Go to https://console.cloud.google.com/")
    print("2. Enable Gmail API for your project")
    print("3. Create OAuth 2.0 credentials (Desktop application)")
    print("4. Download credentials.json file to this directory")
    print("5. On first run, you'll be prompted to authorize Gmail access")
    print("\n💡 If credentials.json is not found, Gmail tools will use simulation mode")

# Custom financial analysis tools
@tool
def get_stock_data(symbol: str, period: str = "1mo") -> str:
    """
    Get comprehensive stock data including price, volume, and key metrics.
    
    Args:
        symbol: Stock ticker symbol (e.g., 'AAPL', 'TSLA')
        period: Time period ('1d', '5d', '1mo', '3mo', '6mo', '1y', '2y', '5y', '10y', 'ytd', 'max')
    
    Returns:
        JSON string with stock data including current price, change, volume, market cap, etc.
    """
    try:
        stock = yf.Ticker(symbol)
        
        # Get historical data
        hist = stock.history(period=period)
        if hist.empty:
            return f"No data found for symbol {symbol}"
        
        # Get current info
        info = stock.info
        
        # Calculate key metrics
        current_price = hist['Close'].iloc[-1]
        prev_close = hist['Close'].iloc[-2] if len(hist) > 1 else current_price
        price_change = current_price - prev_close
        price_change_pct = (price_change / prev_close) * 100 if prev_close != 0 else 0
        
        # Get volume data
        avg_volume = hist['Volume'].mean()
        current_volume = hist['Volume'].iloc[-1]
        
        # Compile comprehensive data
        stock_data = {
            "symbol": symbol.upper(),
            "current_price": round(current_price, 2),
            "price_change": round(price_change, 2),
            "price_change_percentage": round(price_change_pct, 2),
            "volume": int(current_volume),
            "average_volume": int(avg_volume),
            "market_cap": info.get("marketCap", "N/A"),
            "pe_ratio": info.get("trailingPE", "N/A"),
            "52_week_high": info.get("fiftyTwoWeekHigh", "N/A"),
            "52_week_low": info.get("fiftyTwoWeekLow", "N/A"),
            "dividend_yield": info.get("dividendYield", "N/A"),
            "beta": info.get("beta", "N/A"),
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "period_analyzed": period,
            "data_timestamp": datetime.now().isoformat()
        }
        
        return json.dumps(stock_data, indent=2)
        
    except Exception as e:
        return f"Error retrieving data for {symbol}: {str(e)}"

@tool 
def get_financial_ratios(symbol: str) -> str:
    """
    Get key financial ratios and valuation metrics for fundamental analysis.
    
    Args:
        symbol: Stock ticker symbol
        
    Returns:
        JSON string with financial ratios and valuation metrics
    """
    try:
        stock = yf.Ticker(symbol)
        info = stock.info
        
        financial_ratios = {
            "symbol": symbol.upper(),
            "valuation_ratios": {
                "pe_ratio": info.get("trailingPE", "N/A"),
                "forward_pe": info.get("forwardPE", "N/A"), 
                "peg_ratio": info.get("pegRatio", "N/A"),
                "price_to_book": info.get("priceToBook", "N/A"),
                "price_to_sales": info.get("priceToSalesTrailing12Months", "N/A"),
                "enterprise_value": info.get("enterpriseValue", "N/A"),
                "ev_to_revenue": info.get("enterpriseToRevenue", "N/A"),
                "ev_to_ebitda": info.get("enterpriseToEbitda", "N/A")
            },
            "profitability_ratios": {
                "profit_margin": info.get("profitMargins", "N/A"),
                "operating_margin": info.get("operatingMargins", "N/A"), 
                "return_on_assets": info.get("returnOnAssets", "N/A"),
                "return_on_equity": info.get("returnOnEquity", "N/A"),
                "revenue_growth": info.get("revenueGrowth", "N/A"),
                "earnings_growth": info.get("earningsGrowth", "N/A")
            },
            "financial_health": {
                "total_cash": info.get("totalCash", "N/A"),
                "total_debt": info.get("totalDebt", "N/A"),
                "debt_to_equity": info.get("debtToEquity", "N/A"),
                "current_ratio": info.get("currentRatio", "N/A"),
                "quick_ratio": info.get("quickRatio", "N/A")
            },
            "analyst_data": {
                "target_mean_price": info.get("targetMeanPrice", "N/A"),
                "recommendation_mean": info.get("recommendationMean", "N/A"),
                "number_of_analyst_opinions": info.get("numberOfAnalystOpinions", "N/A")
            }
        }
        
        return json.dumps(financial_ratios, indent=2)
        
    except Exception as e:
        return f"Error retrieving financial ratios for {symbol}: {str(e)}"

def setup_gmail_tools():
    """
    Setup Gmail tools using the real LangChain Gmail toolkit.
    Returns list of Gmail tools for investment research.
    """
    try:
        # Try to get Gmail credentials - this will handle OAuth flow
        credentials = get_gmail_credentials(
            token_file="token.json",
            scopes=["https://mail.google.com/"],  # Full Gmail access for sending emails
            client_secrets_file="credentials.json",  # User must provide this file
        )
        
        # Build Gmail API resource
        api_resource = build_resource_service(credentials=credentials)
        
        # Create Gmail toolkit
        gmail_toolkit = GmailToolkit(api_resource=api_resource)
        
        # Get all Gmail tools
        gmail_tools = gmail_toolkit.get_tools()
        
        print("✅ Gmail toolkit successfully configured!")
        print(f"📧 Available Gmail tools: {[tool.name for tool in gmail_tools]}")
        
        return gmail_tools
        
    except Exception as e:
        print(f"⚠️ Gmail setup failed: {e}")
        print("📧 Using simulated email tool instead")
        
        # Fallback to simulated tool if Gmail setup fails
        @tool
        def send_investment_email_fallback(recipient: str, subject: str, content: str) -> str:
            """
            Fallback email tool when Gmail is not configured.
            
            Args:
                recipient: Email address of recipient
                subject: Email subject line
                content: Email content/body
                
            Returns:
                Confirmation message
            """
            print(f"📧 SIMULATED EMAIL (Gmail not configured):")
            print(f"To: {recipient}")
            print(f"Subject: {subject}")
            print(f"Content Preview: {content[:100]}...")
            
            return f"Simulated email sent to {recipient} with subject '{subject}' (Gmail not configured)"
        
        return [send_investment_email_fallback]

# Create tool belt following notebook pattern
def create_tool_belt():
    """Create the tool belt with financial analysis tools including real Gmail integration"""
    
    # Setup financial news tool 
    yahoo_finance_news_tool = YahooFinanceNewsTool()
    
    # Setup general company sentiment research tool
    tavily_tool = TavilySearchResults(
        max_results=5,
        search_depth="advanced",
        include_answer=True,
        include_raw_content=False,
        include_images=False,
        include_domains=["reuters.com", "techcrunch.com", "cnn.com", "bbc.com", "forbes.com", "wsj.com"]
    )
    
    # Analysis tools only - Gmail tools are handled separately in send_final_email node
    tool_belt = [
        yahoo_finance_news_tool,   # Financial and stock data (earnings, stock news)
        tavily_tool,               # General company sentiment (public perception, reputation)
        get_stock_data,            # Stock price and technical data
        get_financial_ratios,      # Financial metrics and ratios
        # NOTE: Gmail tools are NOT included here - they're only used in send_final_email node
    ]
    
    return tool_belt

# Model setup following notebook pattern
def setup_model():
    """Setup the LLM with tools bound"""
    model = ChatOpenAI(model="gpt-4-turbo-preview", temperature=0)
    tool_belt = create_tool_belt()
    model = model.bind_tools(tool_belt)
    return model, tool_belt

# State definition following notebook pattern
class AgentState(TypedDict):
    """
    Agent state following notebook best practices.
    Enhanced with investment-specific context tracking.
    """
    messages: Annotated[list, add_messages]
    stock_symbol: str
    research_data: Dict[str, Any]
    analysis_complete: bool
    user_email: str
    email_status: Dict[str, Any]  # Email delivery status and metadata
    
# LangGraph node implementations
def call_investment_agent(state):
    """
    Main agent node that decides what investment analysis to perform.
    Enhanced with investment-specific context and reasoning.
    """
    model, _ = setup_model()
    
    # Enhanced system message for investment analysis
    investment_system_message = """
    You are an expert investment research assistant. Your goal is to provide comprehensive, 
    data-driven investment analysis using available tools.
    
    Your available tools include:
    1. YahooFinanceNewsTool - Use for stock-specific financial news and earnings data
    2. TavilySearchResults - Use for general company sentiment, analyst opinions, and market research
    3. get_stock_data - Retrieve current price, volume, and technical indicators
    4. get_financial_ratios - Get fundamental metrics (P/E, debt ratios, margins)
    
    Tool Usage Strategy:
    - Use YahooFinanceNewsTool for financial and stock data: earnings reports, stock news, financial developments
    - Use TavilySearchResults for general company sentiment: public perception, brand reputation, non-financial news
    - Always combine both intelligence sources for comprehensive analysis
    - Use financial tools (get_stock_data, get_financial_ratios) for quantitative metrics
    - Focus ONLY on analysis - email sending is handled automatically when analysis is complete
    
    When analyzing investments, always:
    - Gather financial/stock data using Yahoo Finance News (earnings, financial developments)
    - Research general company sentiment using Tavily (public perception, brand reputation)
    - Analyze current price trends and technical indicators
    - Review fundamental metrics (P/E, debt-to-equity, growth rates)
    - Assess risk factors and potential catalysts
    - Provide actionable investment insights with data backing
    
    Analysis Completion:
    - Focus on thorough analysis using both financial data and market sentiment
    - Provide comprehensive insights with quantitative data and qualitative research
    - Structure analysis with: Executive Summary, Financial Analysis, Market Sentiment, Investment Recommendation
    - Do NOT attempt to send emails - this is handled automatically when your analysis is sufficient
    """
    
    messages = [{"role": "system", "content": investment_system_message}] + state["messages"]
    response = model.invoke(messages)
    
    return {"messages": [response]}

def execute_tools(state):
    """
    Tool execution node using prebuilt ToolNode pattern from notebook.
    Enhanced with investment-specific error handling.
    """
    from langgraph.prebuilt import ToolNode
    
    tool_belt = create_tool_belt()
    tool_node = ToolNode(tool_belt)
    
    # Execute tools and capture any financial data for state tracking
    result = tool_node.invoke(state)
    
    # Extract stock symbol and research data from tool calls for state tracking
    updated_state = {"messages": result["messages"]}
    
    # Check if we have new financial data to track
    for message in result["messages"]:
        if hasattr(message, 'content') and isinstance(message.content, str):
            try:
                # Try to parse financial data from tool responses
                if '"symbol"' in message.content and '"current_price"' in message.content:
                    import json
                    data = json.loads(message.content)
                    updated_state["stock_symbol"] = data.get("symbol", state.get("stock_symbol", ""))
                    updated_state["research_data"] = {
                        **state.get("research_data", {}),
                        "stock_data": data
                    }
            except (json.JSONDecodeError, TypeError):
                pass  # Continue if parsing fails
    
    return updated_state

# Conditional logic following notebook pattern with investment-specific enhancements
def should_continue_analysis(state):
    """
    Enhanced conditional logic for investment analysis workflow.
    Includes helpfulness check and cycle limits following notebook pattern.
    """
    import logging
    
    # Setup logging for conditional edge decisions
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger("ConditionalEdge")
    
    last_message = state["messages"][-1]
    message_count = len(state["messages"])
    
    logger.info("🔍 CONDITIONAL EDGE DECISION LOGIC")
    logger.info(f"📊 Current message count: {message_count}")
    logger.info(f"📝 Last message type: {type(last_message).__name__}")
    
    # First check: Does the agent want to use tools?
    has_tool_calls = hasattr(last_message, 'tool_calls') and last_message.tool_calls
    logger.info(f"🔧 Tool calls detected: {has_tool_calls}")
    
    if has_tool_calls:
        tool_names = [tc.get('function', {}).get('name', 'unknown') for tc in last_message.tool_calls]
        logger.info(f"🛠️  Tools to execute: {tool_names}")
        logger.info("➡️  DECISION: execute_tools")
        return "execute_tools"
    
    # Second check: Cycle limit (following notebook pattern)
    if message_count > 15:
        logger.info("⚠️  Cycle limit reached (>15 messages)")
        logger.info("➡️  DECISION: end (cycle limit)")
        return "end"
    
    # Third check: Investment-specific helpfulness evaluation
    initial_query = state["messages"][0] if state["messages"] else None
    final_response = last_message
    
    if initial_query and final_response:
        logger.info("🤔 Starting helpfulness evaluation...")
        
        initial_content = initial_query.content if hasattr(initial_query, 'content') else str(initial_query)
        final_content = final_response.content if hasattr(final_response, 'content') else str(final_response)
        
        logger.info(f"❓ Initial query preview: {initial_content[:100]}...")
        logger.info(f"💬 Final response preview: {final_content[:100]}...")
        
        # Investment-specific helpfulness check
        helpfulness_result = evaluate_investment_helpfulness(initial_content, final_content)
        
        logger.info(f"📈 Helpfulness evaluation result: {helpfulness_result}")
        
        if helpfulness_result == "helpful":
            logger.info("✅ Analysis deemed sufficient!")
            logger.info("➡️  DECISION: end → send_final_email")
            return "end"
        elif helpfulness_result == "need_more_analysis":
            logger.info("📚 Analysis needs more research")
            logger.info("➡️  DECISION: continue_research")
            return "continue_research"
    else:
        logger.info("⚠️  Missing initial query or final response")
    
    logger.info("🔄 Default fallback")
    logger.info("➡️  DECISION: end (default)")
    return "end"

def evaluate_investment_helpfulness(initial_query: str, final_response: str) -> str:
    """
    Investment-specific helpfulness evaluation following notebook pattern.
    Enhanced for financial analysis quality assessment.
    """
    import logging
    
    logger = logging.getLogger("HelpfulnessEvaluator")
    
    logger.info("📊 HELPFULNESS EVALUATION STARTING")
    logger.info(f"📝 Query length: {len(initial_query)} chars")
    logger.info(f"💬 Response length: {len(final_response)} chars")
    
    # Check for key investment analysis components
    response_lower = final_response.lower()
    has_financial_data = any(term in response_lower for term in ['ratio', 'revenue', 'profit', 'earnings', 'valuation', 'price'])
    has_market_sentiment = any(term in response_lower for term in ['sentiment', 'news', 'market', 'analyst', 'recommendation'])
    has_specific_numbers = any(char.isdigit() for char in final_response)
    
    logger.info(f"🔍 Content analysis - Financial data: {has_financial_data}, Market sentiment: {has_market_sentiment}, Numbers: {has_specific_numbers}")
    
    investment_helpfulness_prompt = """
    You are evaluating the quality of investment research analysis. 
    
    Given an initial investment query and a final response, determine if the response is:
    - HELPFUL: Contains specific financial data, clear analysis, and actionable insights
    - NEED_MORE_ANALYSIS: Lacks sufficient data, analysis depth, or actionable conclusions
    
    A helpful investment analysis should include:
    1. Relevant financial metrics (price, ratios, market data)
    2. Current market context and news sentiment  
    3. Clear reasoning and risk assessment
    4. Actionable insights or recommendations
    
    Respond with EXACTLY one word: "helpful" or "need_more_analysis"
    
    Initial Query:
    {initial_query}
    
    Final Response:  
    {final_response}
    """
    
    try:
        logger.info("🤖 Invoking LLM for helpfulness evaluation...")
        helpfulness_model = ChatOpenAI(model="gpt-4-turbo-preview", temperature=0)
        helpfulness_prompt_template = PromptTemplate.from_template(investment_helpfulness_prompt)
        helpfulness_chain = helpfulness_prompt_template | helpfulness_model | StrOutputParser()
        
        result = helpfulness_chain.invoke({
            "initial_query": initial_query,
            "final_response": final_response
        })
        
        logger.info(f"🎯 Raw LLM response: '{result}'")
        
        # Parse the result - expect "helpful" or "need_more_analysis"
        result_clean = result.strip().lower()
        if "helpful" in result_clean and "need_more_analysis" not in result_clean:
            logger.info("✅ LLM determined: HELPFUL")
            return "helpful"
        else:
            logger.info("📚 LLM determined: NEED_MORE_ANALYSIS")
            return "need_more_analysis"
            
    except Exception as e:
        logger.error(f"❌ Error in helpfulness evaluation: {e}")
        logger.info("🔄 Defaulting to 'helpful' due to evaluation error")
        return "helpful"  # Default to helpful if evaluation fails

def continue_research_node(state):
    """
    Node to continue research when initial analysis is insufficient.
    Provides specific guidance for deeper investment analysis.
    """
    
    continue_research_prompt = """
    The initial investment analysis was insufficient. Please conduct deeper research by:
    
    1. If you haven't analyzed financial ratios, get comprehensive financial metrics
    2. If you lack market context, search for recent news and market sentiment
    3. If analysis is incomplete, provide specific investment recommendations with risk assessment
    4. Consider getting additional time periods of data (3mo, 6mo, 1y) for trend analysis
    
    Focus on providing actionable investment insights with clear reasoning and risk factors.
    """
    
    model, _ = setup_model()
    continue_message = AIMessage(content=continue_research_prompt)
    
    return {"messages": [continue_message]}

def create_send_final_email_node():
    """
    Factory function that creates the send_final_email node with pre-initialized Gmail tools.
    Following LangGraph best practices for tool initialization.
    """
    # Initialize Gmail tools ONCE when creating the node
    try:
        gmail_tools = setup_gmail_tools()
        send_tool = None
        for tool in gmail_tools:
            if "send" in tool.name.lower():
                send_tool = tool
                break
        
        if not send_tool:
            print("⚠️ No Gmail send tool found - using fallback")
            send_tool = None
            
    except Exception as e:
        print(f"⚠️ Gmail setup failed: {e} - will use fallback")
        send_tool = None
    
    def send_final_email(state):
        """
        Node that sends the final investment analysis email when analysis is complete and sufficient.
        Uses pre-initialized Gmail tools for efficiency.
        """
        try:
            if send_tool:
                # Get the final analysis from the last message
                last_message = state["messages"][-1]
                
                # DEBUG: Check what we're getting from the last message
                print(f"🔍 DEBUG - Last message extraction:")
                print(f"   📝 last_message type: {type(last_message)}")
                print(f"   📝 has content attr: {hasattr(last_message, 'content')}")
                if hasattr(last_message, 'content'):
                    print(f"   📝 content type: {type(last_message.content)}")
                    print(f"   📝 content is None: {last_message.content is None}")
                    if last_message.content:
                        print(f"   📝 content preview: {last_message.content[:100]}...")
                    else:
                        print(f"   📝 content value: {last_message.content}")
                
                analysis_content = last_message.content if hasattr(last_message, 'content') else str(last_message)
                
                # DEBUG: Check what analysis_content becomes
                print(f"🔍 DEBUG - Analysis content after extraction:")
                print(f"   📝 analysis_content type: {type(analysis_content)}")
                print(f"   📝 analysis_content is None: {analysis_content is None}")
                if analysis_content:
                    print(f"   📝 analysis_content length: {len(analysis_content)} chars")
                else:
                    print(f"   📝 analysis_content value: {analysis_content}")
                
                # SAFEGUARD: Ensure analysis_content is never None
                if analysis_content is None:
                    analysis_content = "No analysis content available"
                    print(f"⚠️ WARNING: analysis_content was None, using fallback")
                elif not analysis_content or analysis_content.strip() == "":
                    analysis_content = "Empty analysis content"
                    print(f"⚠️ WARNING: analysis_content was empty, using fallback")
                
                # Extract stock symbol from state or messages
                stock_symbol = state.get("stock_symbol", "Investment")
                user_email = state.get("user_email", "shah.khubi@gmail.com")
                
                # Validate email address
                if not user_email or user_email.strip() == "":
                    user_email = "shah.khubi@gmail.com"
                    print(f"⚠️  Empty email, using default: {user_email}")
                
                # Send email with final analysis
                try:
                    email_result = send_tool.invoke({
                        'message': f"""Investment Research Analysis Report

{analysis_content}

---
Generated by Investment Research Assistant
Dual-Source Intelligence: Yahoo Finance News + Tavily Market Research
""",
                        'to': [user_email],
                        'subject': f'Investment Analysis Report - {stock_symbol}'
                    })
                    print(f"✅ Email sent successfully: {email_result}")
                    
                    # Return the ANALYSIS CONTENT for evaluation, plus email status
                    return {
                        "messages": [AIMessage(content=analysis_content)],  # Original analysis for evaluation
                        "analysis_complete": True,
                        "email_status": {
                            "sent": True,
                            "recipient": user_email,
                            "message_id": email_result,
                            "subject": f'Investment Analysis Report - {stock_symbol}'
                        }
                    }
                    
                except Exception as email_error:
                    print(f"❌ Email sending failed with parameters:")
                    print(f"   📧 to: {[user_email]}")
                    print(f"   📋 subject: 'Investment Analysis Report - {stock_symbol}'")
                    
                    # Return the ANALYSIS CONTENT for evaluation, even if email failed
                    return {
                        "messages": [AIMessage(content=analysis_content)],  # Original analysis for evaluation
                        "analysis_complete": True,
                        "email_status": {
                            "sent": False,
                            "recipient": user_email,
                            "error": str(email_error),
                            "subject": f'Investment Analysis Report - {stock_symbol}'
                        }
                    }
            else:
                # Return the ANALYSIS CONTENT for evaluation, email tool unavailable
                return {
                    "messages": [AIMessage(content=analysis_content)],  # Original analysis for evaluation
                    "analysis_complete": True,
                    "email_status": {
                        "sent": False,
                        "recipient": user_email,
                        "error": "Email tool not available",
                        "subject": f'Investment Analysis Report - {stock_symbol}'
                    }
                }
                
        except Exception as e:
            return {
                "messages": [AIMessage(content=f"⚠️ Email sending failed: {str(e)} - Analysis complete but not sent")],
                "analysis_complete": True
            }
    
    return send_final_email

# Graph construction following notebook pattern
def create_investment_research_graph():
    """
    Create the investment research LangGraph following notebook best practices.
    Enhanced with investment-specific workflow and conditional logic.
    """
    
    # Create the graph with our enhanced AgentState
    workflow = StateGraph(AgentState)
    
    # Create the email node with pre-initialized Gmail tools (LangGraph best practice)
    email_node = create_send_final_email_node()
    
    # Add nodes following notebook pattern
    workflow.add_node("investment_agent", call_investment_agent)
    workflow.add_node("execute_tools", execute_tools)
    workflow.add_node("continue_research", continue_research_node)
    workflow.add_node("send_final_email", email_node)
    
    # Set entry point
    workflow.set_entry_point("investment_agent")
    
    # Add conditional edges with investment-specific logic
    workflow.add_conditional_edges(
        "investment_agent",
        should_continue_analysis,
        {
            "execute_tools": "execute_tools",
            "continue_research": "continue_research", 
            "end": "send_final_email"  # Route to email sending when analysis is complete
        }
    )
    
    # Tool execution always returns to agent for next decision
    workflow.add_edge("execute_tools", "investment_agent")
    
    # Continue research returns to agent for deeper analysis
    workflow.add_edge("continue_research", "investment_agent")
    
    # Email sending is the final step
    workflow.add_edge("send_final_email", END)
    
    # Compile the graph
    investment_research_app = workflow.compile()
    
    return investment_research_app

# Evaluation setup following notebook pattern
def create_evaluation_dataset():
    """
    Create evaluation dataset for investment research assistant following notebook best practices.
    Enhanced with investment-specific questions and expected outcomes.
    """
    
    # Investment questions with paired evaluation criteria
    evaluation_examples = [
        {
            "input": {"question": "Analyze Tesla (TSLA) stock performance and provide investment recommendation"},
            "criteria": {"must_mention": ["price", "financial", "recommendation"], "analysis_depth": "comprehensive"}
        },
        # {
        #     "input": {"question": "What are the key financial ratios for Apple (AAPL) and should I invest?"},
        #     "criteria": {"must_mention": ["ratio", "PE", "financial", "investment"], "analysis_depth": "detailed"}
        # },
        # {
        #     "input": {"question": "Give me a comprehensive analysis of Microsoft (MSFT) including recent news and financial health"},
        #     "criteria": {"must_mention": ["financial", "news", "analysis", "Microsoft"], "analysis_depth": "comprehensive"}
        # },
        # {
        #     "input": {"question": "Is NVIDIA (NVDA) overvalued? Provide detailed financial analysis and market sentiment"},
        #     "criteria": {"must_mention": ["overvalued", "financial", "NVIDIA", "valuation"], "analysis_depth": "detailed"}
        # },
        # {
        #     "input": {"question": "Compare Amazon (AMZN) current valuation with historical metrics and industry peers"},
        #     "criteria": {"must_mention": ["valuation", "Amazon", "metrics", "comparison"], "analysis_depth": "comparative"}
        # },
        # {
        #     "input": {"question": "Analyze Google/Alphabet (GOOGL) investment potential with focus on AI developments"},
        #     "criteria": {"must_mention": ["Google", "AI", "investment", "analysis"], "analysis_depth": "sector-focused"}
        # },
        # {
        #     "input": {"question": "Provide investment analysis for Berkshire Hathaway (BRK.B) including Warren Buffett's latest moves"},
        #     "criteria": {"must_mention": ["Berkshire", "Buffett", "investment", "analysis"], "analysis_depth": "comprehensive"}
        # },
        # {
        #     "input": {"question": "Should I buy Netflix (NFLX) stock? Include competitive analysis and growth prospects"},
        #     "criteria": {"must_mention": ["Netflix", "competitive", "growth", "buy"], "analysis_depth": "strategic"}
        # }
    ]
    
    return evaluation_examples

def setup_langsmith_evaluation():
    """
    Setup LangSmith evaluation following notebook best practices.
    Enhanced for investment research quality assessment.
    """
    
    client = Client()
    
    # Create dataset with investment-specific naming
    dataset_name = f"Investment-Research-Assistant-Evaluation-{uuid4().hex[0:8]}"
    
    dataset = client.create_dataset(
        dataset_name=dataset_name,
        description="Investment research questions to evaluate comprehensive financial analysis capability"
    )
    
    # Get evaluation examples
    evaluation_examples = create_evaluation_dataset()
    
    # Create examples with proper input/output structure
    inputs = []
    outputs = []
    for example in evaluation_examples:
        inputs.append(example["input"])  # {"question": "..."}
        outputs.append(example["criteria"])  # Store criteria as metadata in outputs for evaluators
    
    client.create_examples(
        inputs=inputs,
        outputs=outputs,
        dataset_id=dataset.id,
    )
    
    return client, dataset_name

# Custom evaluators following notebook pattern
@run_evaluator
def investment_comprehensiveness_evaluator(run, example) -> EvaluationResult:
    """
    Evaluate comprehensiveness of investment analysis following notebook pattern.
    Enhanced for financial analysis depth and quality.
    """
    # Debug: Let's see what we actually get
    print(f"🔍 DEBUG - run.outputs type: {type(run.outputs)}")
    print(f"🔍 DEBUG - run.outputs content: {run.outputs}")
    print(f"🔍 DEBUG - example.outputs: {example.outputs}")
    
    # Access analysis content from the evaluation output structure
    if isinstance(run.outputs, dict) and "analysis_content" in run.outputs:
        prediction = run.outputs["analysis_content"]
        print(f"🔍 Using analysis_content: {prediction[:100] if prediction else 'None'}...")
    elif isinstance(run.outputs, dict):
        prediction = run.outputs.get("output", "nothing")
        print(f"🔍 Using dict access: {prediction[:100] if prediction else 'None'}...")
    else:
        prediction = str(run.outputs) if run.outputs else "nothing"
        print(f"🔍 Using direct access: {prediction[:100] if prediction else 'None'}...")
    
    # Ensure prediction is not None
    if prediction is None:
        prediction = "nothing"
    
    # Get evaluation criteria from example outputs (these are the criteria we stored)
    criteria = example.outputs or {}
    required_mentions = criteria.get("must_mention") or []
    analysis_depth = criteria.get("analysis_depth", "basic")
    
    # Check for required financial terms
    mentions_score = sum(1 for term in required_mentions if term.lower() in prediction.lower())
    mentions_ratio = mentions_score / len(required_mentions) if required_mentions else 1.0
    
    # Investment-specific depth scoring
    depth_indicators = {
        "financial_data": ["price", "PE", "ratio", "revenue", "profit", "debt", "cash"],
        "market_context": ["news", "sentiment", "market", "industry", "competition"],
        "analysis_quality": ["recommendation", "risk", "valuation", "growth", "analysis"],
        "actionable_insights": ["buy", "sell", "hold", "target", "outlook", "invest"]
    }
    
    depth_score = 0
    total_categories = len(depth_indicators)
    
    for category, indicators in depth_indicators.items():
        category_hits = sum(1 for indicator in indicators if indicator.lower() in prediction.lower())
        if category_hits > 0:
            depth_score += 1
    
    depth_ratio = depth_score / total_categories
    
    # Combine scores with weighting
    final_score = (mentions_ratio * 0.4) + (depth_ratio * 0.6)
    
    # Adjust for expected analysis depth
    depth_multiplier = {
        "basic": 1.0,
        "detailed": 1.1, 
        "comprehensive": 1.2,
        "comparative": 1.15,
        "sector-focused": 1.1,
        "strategic": 1.15
    }
    
    final_score *= depth_multiplier.get(analysis_depth, 1.0)
    final_score = min(final_score, 1.0)  # Cap at 1.0
    
    return EvaluationResult(
        key="investment_comprehensiveness",
        score=final_score,
        comment=f"Found {mentions_score}/{len(required_mentions)} required terms, "
                f"covered {depth_score}/{total_categories} analysis categories"
    )

@run_evaluator
def financial_accuracy_evaluator(run, example) -> EvaluationResult:
    """
    Evaluate financial accuracy and data usage following notebook pattern.
    Checks for presence of actual financial data and metrics.
    """
    # Handle the new evaluation output structure
    if isinstance(run.outputs, dict) and "analysis_content" in run.outputs:
        prediction = run.outputs["analysis_content"]
    elif isinstance(run.outputs, dict):
        prediction = run.outputs.get("output", "nothing")
    else:
        prediction = str(run.outputs) if run.outputs else "nothing"
    
    # Ensure prediction is not None
    if prediction is None:
        prediction = "nothing"
    
    # Financial data indicators
    financial_data_patterns = [
        r'\$\d+\.?\d*',  # Dollar amounts
        r'\d+\.?\d*%',   # Percentages  
        r'P/E.*\d+',     # P/E ratios
        r'\d+\.?\d*[Bb]', # Billions
        r'\d+\.?\d*[Mm]', # Millions
        r'ratio.*\d+',    # Various ratios
        r'\d{4}-\d{2}-\d{2}' # Dates
    ]
    
    import re
    financial_data_found = 0
    for pattern in financial_data_patterns:
        if re.search(pattern, prediction):
            financial_data_found += 1
    
    # Score based on financial data richness
    max_expected_patterns = len(financial_data_patterns)
    accuracy_score = min(financial_data_found / (max_expected_patterns * 0.5), 1.0)
    
    # Bonus for specific financial terms
    financial_terms = ["market cap", "revenue", "profit margin", "debt", "cash flow", 
                      "earnings", "dividend", "beta", "volatility"]
    terms_found = sum(1 for term in financial_terms if term.lower() in prediction.lower())
    term_bonus = min(terms_found / len(financial_terms), 0.3)
    
    final_score = min(accuracy_score + term_bonus, 1.0)
    
    return EvaluationResult(
        key="financial_accuracy",
        score=final_score,
        comment=f"Found {financial_data_found} financial data patterns, "
                f"{terms_found} specific financial terms"
    )

@run_evaluator  
def actionable_insights_evaluator(run, example) -> EvaluationResult:
    """
    Evaluate presence of actionable investment insights following notebook pattern.
    Checks for clear recommendations and reasoning.
    """
    # Handle the new evaluation output structure
    if isinstance(run.outputs, dict) and "analysis_content" in run.outputs:
        prediction = run.outputs["analysis_content"]
    elif isinstance(run.outputs, dict):
        prediction = run.outputs.get("output", "nothing")
    else:
        prediction = str(run.outputs) if run.outputs else "nothing"
    
    # Ensure prediction is not None
    if prediction is None:
        prediction = "nothing"
    
    print(f"🔍 Actionable insights evaluator prediction: {prediction[:100]}...")
    
    # Actionable insight indicators
    action_indicators = [
        "recommend", "suggest", "advise", "should", "consider",
        "buy", "sell", "hold", "avoid", "target price",
        "upside", "downside", "risk", "opportunity", "outlook"
    ]
    
    reasoning_indicators = [
        "because", "due to", "given", "based on", "analysis shows",
        "indicates", "suggests", "implies", "evidence", "data shows"
    ]
    
    actions_found = sum(1 for indicator in action_indicators 
                       if indicator.lower() in prediction.lower())
    reasoning_found = sum(1 for indicator in reasoning_indicators 
                         if indicator.lower() in prediction.lower())
    
    # Score calculation
    action_score = min(actions_found / 3, 1.0)  # Expect at least 3 action indicators
    reasoning_score = min(reasoning_found / 2, 1.0)  # Expect at least 2 reasoning indicators
    
    final_score = (action_score * 0.6) + (reasoning_score * 0.4)
    
    return EvaluationResult(
        key="actionable_insights", 
        score=final_score,
        comment=f"Found {actions_found} action indicators, {reasoning_found} reasoning indicators"
    )

@run_evaluator
def email_delivery_evaluator(run, example) -> EvaluationResult:
    """
    Evaluate email delivery functionality separately from content quality.
    Checks if email was sent successfully and contains proper metadata.
    """
    # Access the evaluation output structure
    evaluation_output = run.outputs
    
    print(f"🔍 Email delivery evaluator - checking evaluation output: {type(evaluation_output)}")
    
    # Get email status from the evaluation output
    email_status = None
    if isinstance(evaluation_output, dict) and "email_status" in evaluation_output:
        email_status = evaluation_output["email_status"]
        print(f"📧 Email status extracted: {email_status}")
    else:
        print(f"⚠️ No email_status found in evaluation output: {evaluation_output}")
        return EvaluationResult(
            key="email_delivery",
            score=0.0,
            comment="Email status not available in evaluation output"
        )
    
    # Handle case where email_status is None or empty
    if email_status is None:
        email_status = {}
    
    # Evaluate email delivery success
    email_sent = email_status.get("sent", False)
    has_recipient = bool(email_status.get("recipient"))
    has_subject = bool(email_status.get("subject"))
    
    # Score based on delivery and metadata completeness
    delivery_score = 1.0 if email_sent else 0.0
    metadata_score = (has_recipient + has_subject) / 2.0
    
    final_score = (delivery_score * 0.7) + (metadata_score * 0.3)
    
    status = "✅ Sent" if email_sent else f"❌ Failed: {email_status.get('error', 'Unknown')}"
    
    return EvaluationResult(
        key="email_delivery",
        score=final_score,
        comment=f"Email delivery: {status}, Recipient: {email_status.get('recipient', 'N/A')}"
    )

# Workflow wrapper for evaluation following notebook pattern
def create_evaluation_chain():
    """
    Create evaluation-ready chain following notebook pattern.
    Wraps the LangGraph workflow for LangSmith compatibility.
    """
    
    investment_graph = create_investment_research_graph()
    
    def convert_inputs(input_object):
        """Convert evaluation inputs to agent state format"""
        question = input_object["question"]
        return {
            "messages": [HumanMessage(content=question)],
            "stock_symbol": "",
            "research_data": {},
            "analysis_complete": False,
            "user_email": "shah.khubi@gmail.com",
            "email_status": {}  # Initialize empty email status
        }
    
    def parse_output(final_state):
        """Extract final response for evaluation - returns both content and email status for evaluators"""
        print(f"🔍 DEBUG - parse_output called with final_state type: {type(final_state)}")
        print(f"🔍 DEBUG - final_state keys: {list(final_state.keys()) if isinstance(final_state, dict) else 'Not a dict'}")
        
        if final_state["messages"]:
            print(f"🔍 DEBUG - messages count: {len(final_state['messages'])}")
            last_message = final_state["messages"][-1]
            print(f"🔍 DEBUG - last message type: {type(last_message)}")
            print(f"🔍 DEBUG - last message has content: {hasattr(last_message, 'content')}")
            
            final_content = last_message.content
            print(f"🔍 DEBUG - final_content type: {type(final_content)}")
            print(f"🔍 DEBUG - final_content is None: {final_content is None}")
            if final_content:
                print(f"🔍 DEBUG - final_content preview: {final_content[:100]}...")
            else:
                print(f"🔍 DEBUG - final_content value: {final_content}")
            
            # FINAL SAFEGUARD: Ensure final_content is never None for evaluators
            if final_content is None:
                final_content = "No analysis content available in final state"
                print(f"⚠️ WARNING: final_content was None in parse_output, using fallback")
            elif not final_content or final_content.strip() == "":
                final_content = "Empty analysis content in final state"
                print(f"⚠️ WARNING: final_content was empty in parse_output, using fallback")
            
            # Prepare evaluation output with both content and email status
            evaluation_output = {
                "analysis_content": final_content,
                "email_status": final_state.get("email_status", {
                    "sent": False,
                    "error": "No email status available"
                })
            }
            
            print(f"📧 DEBUG - email status: {evaluation_output['email_status']}")
            print(f"🔍 DEBUG - evaluation_output analysis_content is None: {evaluation_output['analysis_content'] is None}")
            
            # Return both content and email status for evaluators
            return evaluation_output
            
        return {
            "analysis_content": "No response generated",
            "email_status": {
                "sent": False,
                "error": "No messages in final state"
            }
        }
    
    # Create the evaluation chain
    evaluation_chain = convert_inputs | investment_graph | parse_output
    
    return evaluation_chain

# Complete evaluation runner following notebook pattern
def run_investment_evaluation():
    """
    Run complete evaluation following notebook best practices.
    Enhanced for investment research assessment.
    """
    
    print("🔍 Setting up Investment Research Assistant Evaluation...")
    
    # Setup LangSmith
    client, dataset_name = setup_langsmith_evaluation()
    
    # Create evaluation chain
    evaluation_chain = create_evaluation_chain()
    
    # Define evaluators - separate content quality from delivery functionality
    evaluators = [
        investment_comprehensiveness_evaluator,  # Content quality
        financial_accuracy_evaluator,           # Content quality  
        actionable_insights_evaluator,          # Content quality
        email_delivery_evaluator               # Delivery functionality
    ]
    
    print(f"📊 Running evaluation on dataset: {dataset_name}")
    
    # Run evaluation
    experiment_results = client.evaluate(
        evaluation_chain,
        data=dataset_name,
        evaluators=evaluators,
        experiment_prefix=f"Investment-Research-Evaluation-{uuid4().hex[0:4]}",
        metadata={
            "version": "1.0.0",
            "model": "gpt-4-turbo-preview",
            "evaluation_type": "investment_research_comprehensive"
        }
    )
    
    print("✅ Evaluation completed!")
    print(f"📈 Results: {experiment_results}")
    
    return experiment_results

# Main usage functions following notebook pattern
async def run_investment_analysis(query: str, user_email: str = "shah.khubi@gmail.com", stream_updates: bool = True):
    """
    Run investment analysis with streaming updates following notebook pattern.
    Enhanced with proper error handling and state management.
    """
    
    try:
        # Create the graph
        investment_graph = create_investment_research_graph()
        
        # Prepare initial state
        initial_state = {
            "messages": [HumanMessage(content=query)],
            "stock_symbol": "",
            "research_data": {},
            "analysis_complete": False,
            "user_email": user_email,
            "email_status": {}  # Initialize empty email status
        }
        
        print(f"🔍 Starting investment analysis: {query[:50]}...")
        print("=" * 60)
        
        if stream_updates:
            # Stream with updates like notebook examples
            async for chunk in investment_graph.astream(initial_state, stream_mode="updates"):
                for node, values in chunk.items():
                    print(f"\n📊 Update from node: '{node}'")
                    if node == "execute_tools" and values.get("messages"):
                        # Show tool usage
                        last_message = values["messages"][-1]
                        if hasattr(last_message, 'name'):
                            print(f"🔧 Tool Used: {last_message.name}")
                    
                    # Show latest message content (truncated)
                    if values.get("messages"):
                        latest_content = values["messages"][-1].content
                        if isinstance(latest_content, str):
                            preview = latest_content[:200] + "..." if len(latest_content) > 200 else latest_content
                            print(f"💬 Content: {preview}")
                    print("-" * 40)
        else:
            # Run without streaming
            final_state = investment_graph.invoke(initial_state)
            
            if final_state.get("messages"):
                final_response = final_state["messages"][-1].content
                print(f"📈 Final Analysis:\n{final_response}")
                
                return final_response
        
    except Exception as e:
        error_msg = f"❌ Error during investment analysis: {str(e)}"
        print(error_msg)
        return error_msg

def run_quick_stock_analysis(symbol: str):
    """
    Quick synchronous stock analysis for testing.
    Useful for debugging and quick checks.
    """
    
    try:
        print(f"📊 Quick analysis for {symbol.upper()}...")
        
        # Get basic stock data
        stock_data = get_stock_data.invoke({"symbol": symbol})
        print(f"📈 Stock Data: {stock_data[:200]}...")
        
        # Get financial ratios  
        ratios = get_financial_ratios.invoke({"symbol": symbol})
        print(f"📊 Financial Ratios: {ratios[:200]}...")
        
        return stock_data, ratios
        
    except Exception as e:
        print(f"❌ Error in quick analysis: {e}")
        return None, None

# Demo examples following notebook pattern
def run_demo_examples():
    """
    Run demo examples following notebook demonstration pattern.
    Shows various investment analysis scenarios.
    """
    
    print("🚀 Investment Research Assistant Demo")
    print("=" * 50)
    
    demo_queries = [
        "Analyze Apple (AAPL) stock and tell me if I should buy it",
        # "What are the key risks with investing in Tesla (TSLA) right now?",
        # "Compare Microsoft (MSFT) and Google (GOOGL) for long-term investment",
        # "Is Amazon (AMZN) undervalued based on current financial metrics?"
    ]
    
    print("📋 Demo Queries:")
    for i, query in enumerate(demo_queries, 1):
        print(f"{i}. {query}")
    
    print("\n" + "=" * 50)
    
    # Run first example
    print("🔍 Running first demo query...")
    
    import asyncio
    try:
        result = asyncio.run(run_investment_analysis(
            demo_queries[0], 
            user_email="shah.khubi@gmail.com",
            stream_updates=True
        ))
        print(f"\n✅ Demo completed successfully!")
        return result
    except Exception as e:
        print(f"❌ Demo failed: {e}")
        return None

# Requirements and setup validation
def validate_environment():
    """
    Validate that all required environment variables and packages are available.
    Following notebook setup validation pattern.
    """
    
    print("🔧 Validating Investment Research Assistant Environment...")
    
    required_env_vars = ["OPENAI_API_KEY", "TAVILY_API_KEY", "LANGCHAIN_API_KEY"]
    missing_vars = []
    
    for var in required_env_vars:
        if var not in os.environ or not os.environ[var]:
            missing_vars.append(var)
    
    if missing_vars:
        print(f"❌ Missing environment variables: {', '.join(missing_vars)}")
        print("Please run setup_environment() to configure these variables.")
        return False
    
    # Test package imports
    try:
        import yfinance
        import langsmith
        from langchain_openai import ChatOpenAI
        from langgraph.graph import StateGraph
        from langchain_google_community import GmailToolkit
        print("✅ All required packages available")
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        print("💡 Run: uv add langchain-google-community[gmail]")
        return False
    
    # Check Gmail credentials (optional)
    if os.path.exists("credentials.json"):
        print("✅ Gmail credentials.json found - Gmail integration enabled")
    else:
        print("⚠️ Gmail credentials.json not found - using simulation mode")
        print("💡 For real Gmail integration, follow Gmail setup instructions")
    
    print("✅ Environment validation completed!")
    return True

# Interactive CLI function
def start_interactive_session():
    """
    Start an interactive investment research session.
    Allows continuous queries until user exits.
    """
    
    print("\n🏦 Investment Research Assistant - Interactive Session")
    print("=" * 60)
    print("Type 'exit' to quit, 'demo' for examples, 'eval' to run evaluation")
    print("Examples:")
    print("  - Analyze Tesla stock")
    print("  - Should I invest in Apple?")
    print("  - Compare Amazon and Microsoft")
    print("=" * 60)
    
    import asyncio
    
    while True:
        try:
            query = input("\n💰 Investment Query: ").strip()
            
            if query.lower() in ['exit', 'quit', 'q']:
                print("👋 Thank you for using Investment Research Assistant!")
                break
            elif query.lower() == 'demo':
                run_demo_examples()
                continue
            elif query.lower() == 'eval':
                run_investment_evaluation()
                continue
            elif not query:
                continue
            
            # Get optional email for reports
            email = input("📧 Email for report (optional): ").strip()
            
            print(f"\n🔍 Analyzing: {query}")
            print("-" * 40)
            
            # Run analysis
            result = asyncio.run(run_investment_analysis(
                query, 
                user_email=email if email else "shah.khubi@gmail.com",
                stream_updates=True
            ))
            
            print("\n" + "=" * 60)
            
        except KeyboardInterrupt:
            print("\n👋 Session interrupted. Goodbye!")
            break
        except Exception as e:
            print(f"❌ Error: {e}")
            print("Please try again or type 'exit' to quit.")

if __name__ == "__main__":
    # Main execution following notebook pattern
    print("🏦 Investment Research Assistant")
    print("Following LangGraph notebook best practices")
    print("=" * 50)
    
    # Validate environment first
    if not validate_environment():
        print("Setting up environment...")
        setup_environment()
    
    # Show available functions
    print("\n📚 Available Functions:")
    print("1. setup_environment() - Configure API keys")
    print("2. run_demo_examples() - See example analyses")
    print("3. run_investment_evaluation() - Run LangSmith evaluation")
    print("4. start_interactive_session() - Interactive analysis")
    print("5. run_quick_stock_analysis('AAPL') - Quick stock check")
    
    # Check if running in interactive mode
    import sys
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "demo":
            run_demo_examples()
        elif command == "eval":
            run_investment_evaluation()
        elif command == "interactive":
            start_interactive_session()
        else:
            print(f"Unknown command: {command}")
    else:
        # Default to showing setup message
        print("\n🚀 To get started:")
        print("   python investment_research_assistant.py demo")
        print("   python investment_research_assistant.py interactive")
        print("   python investment_research_assistant.py eval") 