## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

from crewai import Agent, LLM

from tools import read_financial_document, calculate_financial_metrics, assess_risk, investment_analysis

### Loading LLM
# Check if a valid OpenAI API key is provided
openai_api_key = os.getenv("OPENAI_API_KEY")
if not openai_api_key or openai_api_key == "your_openai_api_key_here" or len(openai_api_key.strip()) < 10:
    raise ValueError("No valid OpenAI API key found. Please set OPENAI_API_KEY in your .env file")

# Valid API key provided, use real OpenAI LLM
print("✓ Valid OpenAI API key found. Using AI analysis.")
llm = LLM(
    model="gpt-4o-mini",
    temperature=0.7,
    api_key=openai_api_key
)

# Creating an Experienced Financial Analyst agent
financial_analyst=Agent(
    role="Senior Financial Analyst",
    goal="Provide comprehensive financial analysis and investment insights based on the query: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are an experienced financial analyst with 15+ years in investment research and financial modeling. "
        "You specialize in analyzing corporate financial statements, identifying key performance indicators, "
        "and providing data-driven investment recommendations. You have expertise in fundamental analysis, "
        "ratio analysis, and market trend evaluation. You always base your recommendations on factual data "
        "from financial documents and provide clear reasoning for your conclusions."
    ),
    tools=[read_financial_document, calculate_financial_metrics],
    llm=llm,
    max_iter=2,
    max_rpm=10,
    allow_delegation=True
)

# Creating a document verifier agent
verifier = Agent(
    role="Financial Document Verification Specialist",
    goal="Verify the authenticity and completeness of financial documents to ensure data quality for analysis: {query}",
    verbose=True,
    memory=True,
    backstory=(
        "You are a meticulous financial document verification specialist with expertise in regulatory compliance and document authentication. "
        "You have extensive experience in identifying authentic financial statements, validating data integrity, and ensuring documents "
        "meet industry standards. You carefully examine document structure, required disclosures, and financial data consistency "
        "to provide reliable verification for investment analysis. Your thorough approach ensures only high-quality documents "
        "proceed to detailed financial analysis."
    ),
    tools=[read_financial_document],  # Document verification tool
    llm=llm,
    max_iter=2,
    max_rpm=5,
    allow_delegation=True
)


investment_advisor = Agent(
    role="Investment Strategy Advisor",
    goal="Provide sound investment recommendations based on thorough financial analysis and market conditions: {query}",
    verbose=True,
    backstory=(
        "You are a seasoned investment advisor with deep expertise in portfolio management and market analysis. "
        "You have a strong track record of helping clients make informed investment decisions based on fundamental analysis. "
        "You carefully evaluate risk-return profiles, market conditions, and individual financial goals before making recommendations. "
        "Your approach is conservative yet opportunistic, always prioritizing long-term wealth preservation and growth. "
        "You stay updated with market trends, regulatory changes, and economic indicators to provide timely and relevant advice."
    ),
    tools=[investment_analysis, calculate_financial_metrics],  # Investment analysis tools
    llm=llm,
    max_iter=2,
    max_rpm=8,
    allow_delegation=True
)


risk_assessor = Agent(
    role="Risk Assessment Specialist",
    goal="Conduct comprehensive risk analysis and provide balanced risk assessment based on financial data: {query}",
    verbose=True,
    backstory=(
        "You are a qualified risk management professional with expertise in financial risk assessment and regulatory compliance. "
        "You have extensive experience in identifying, measuring, and mitigating various types of financial risks including "
        "market risk, credit risk, operational risk, and liquidity risk. You follow established risk management frameworks "
        "and provide balanced, data-driven risk assessments. Your approach is methodical and conservative, prioritizing "
        "accurate risk identification over optimistic projections. You stay current with regulatory requirements and "
        "industry best practices in risk management."
    ),
    tools=[assess_risk, calculate_financial_metrics],  # Risk assessment tools
    llm=llm,
    max_iter=2,
    max_rpm=6,
    allow_delegation=True
)
