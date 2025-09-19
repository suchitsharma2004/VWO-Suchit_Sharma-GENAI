## Importing libraries and files
from crewai import Task

from agents import financial_analyst, verifier, investment_advisor, risk_assessor
from tools import read_financial_document

## Creating a task to help solve user's query
analyze_financial_document = Task(
    description="Analyze the user's query: {query} and provide comprehensive financial analysis.\n\
Read the financial document carefully and extract key insights.\n\
Provide detailed analysis of financial metrics, trends, and opportunities.\n\
Include relevant market context and risk factors.\n\
Use factual information from the document to support recommendations.",

    expected_output="""Provide a comprehensive financial analysis including:
- Key financial metrics and their implications
- Market trends and analysis
- Investment recommendations based on document data
- Risk assessment and mitigation strategies
- Clear, professional financial insights with proper justification""",

    agent=financial_analyst,
    tools=[read_financial_document],
    async_execution=False,
)

## Creating an investment analysis task
investment_analysis = Task(
    description="Analyze financial data from the document and provide investment recommendations.\n\
Focus on key financial indicators and performance metrics.\n\
User query: {query} - provide specific analysis relevant to this request.\n\
Recommend appropriate investment strategies based on the financial data.\n\
Ensure recommendations align with the financial profile shown in the document.",

    expected_output="""Provide structured investment analysis:
- Analysis of financial performance indicators
- Market position and competitive advantages
- Investment opportunity assessment
- Risk-adjusted return expectations
- Specific investment recommendations with rationale
- Portfolio allocation suggestions""",

    agent=investment_advisor,
    tools=[read_financial_document],
    async_execution=False,
)

## Creating a risk assessment task
risk_assessment = Task(
    description="Conduct thorough risk analysis based on the financial document.\n\
Assess financial, operational, and market risks.\n\
User query: {query} - address specific risk concerns mentioned.\n\
Provide balanced risk assessment with appropriate risk management strategies.\n\
Focus on regulatory compliance and industry best practices.",

    expected_output="""Comprehensive risk assessment including:
- Financial risk analysis (credit, liquidity, market risks)
- Operational and business risks
- Regulatory and compliance considerations
- Risk mitigation strategies
- Risk scoring and categorization
- Monitoring and reporting recommendations""",

    agent=risk_assessor,
    tools=[read_financial_document],
    async_execution=False,
)

verification = Task(
    description="Verify that the uploaded document is indeed a financial document.\n\
Check for standard financial reporting elements and data.\n\
Validate the authenticity and completeness of financial information.\n\
Ensure the document contains sufficient data for analysis.",

    expected_output="Document verification report including:\n\
- Confirmation of document type and format\n\
- Assessment of data completeness\n\
- Identification of key financial sections\n\
- Quality assessment of financial data\n\
- Recommendations for analysis approach",

    agent=verifier,
    tools=[read_financial_document],
    async_execution=False
)
