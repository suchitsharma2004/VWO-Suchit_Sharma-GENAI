## Importing libraries and files
import os
from dotenv import load_dotenv
load_dotenv()

import PyPDF2
import re
from crewai.tools import BaseTool
from typing import Type, Dict, List
from pydantic import BaseModel, Field

## Creating custom pdf reader tool
class ReadFinancialDocumentInput(BaseModel):
    """Input schema for ReadFinancialDocument."""
    path: str = Field(default='data/TSLA-Q2-2025-Update.pdf', description="Path to the PDF file")

class ReadFinancialDocumentTool(BaseTool):
    name: str = "read_financial_document"
    description: str = "Tool to read and extract text from financial PDF documents"
    args_schema: Type[BaseModel] = ReadFinancialDocumentInput

    def _run(self, path: str = 'data/TSLA-Q2-2025-Update.pdf') -> str:
        """Tool to read data from a pdf file from a path

        Args:
            path (str, optional): Path of the pdf file. Defaults to 'data/TSLA-Q2-2025-Update.pdf'.

        Returns:
            str: Full Financial Document content
        """
        
        try:
            with open(path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                full_report = ""
                
                for page_num in range(len(reader.pages)):
                    page = reader.pages[page_num]
                    content = page.extract_text()
                    
                    # Clean and format the financial document data
                    # Remove extra whitespaces and format properly
                    while "\n\n" in content:
                        content = content.replace("\n\n", "\n")
                        
                    full_report += content + "\n"
                    
                return full_report
        except Exception as e:
            return f"Error reading PDF: {str(e)}"

## Creating financial metrics calculator tool
class CalculateFinancialMetricsInput(BaseModel):
    """Input schema for CalculateFinancialMetrics."""
    revenue: float = Field(..., description="Revenue figure")
    net_income: float = Field(..., description="Net income figure")
    total_assets: float = Field(default=0, description="Total assets")
    total_equity: float = Field(default=0, description="Total shareholders equity")

class CalculateFinancialMetricsTool(BaseTool):
    name: str = "calculate_financial_metrics"
    description: str = "Calculate key financial ratios and metrics from provided financial data"
    args_schema: Type[BaseModel] = CalculateFinancialMetricsInput

    def _run(self, revenue: float, net_income: float, total_assets: float = 0, total_equity: float = 0) -> str:
        """Calculate key financial metrics and ratios
        
        Args:
            revenue: Company revenue
            net_income: Company net income
            total_assets: Total company assets
            total_equity: Total shareholders equity
            
        Returns:
            str: Calculated financial metrics
        """
        try:
            metrics = {}
            
            # Profit Margin
            if revenue > 0:
                metrics['Profit Margin'] = f"{(net_income / revenue) * 100:.2f}%"
            
            # ROA (Return on Assets)
            if total_assets > 0:
                metrics['ROA'] = f"{(net_income / total_assets) * 100:.2f}%"
                
            # ROE (Return on Equity)
            if total_equity > 0:
                metrics['ROE'] = f"{(net_income / total_equity) * 100:.2f}%"
            
            # Revenue Growth (if comparing periods)
            metrics['Revenue'] = f"${revenue:,.0f}"
            metrics['Net Income'] = f"${net_income:,.0f}"
            
            result = "Financial Metrics Analysis:\n"
            for metric, value in metrics.items():
                result += f"• {metric}: {value}\n"
                
            return result
            
        except Exception as e:
            return f"Error calculating metrics: {str(e)}"

## Creating risk assessment tool
class AssessRiskInput(BaseModel):
    """Input schema for AssessRisk."""
    debt_to_equity: float = Field(default=0, description="Debt to equity ratio")
    current_ratio: float = Field(default=0, description="Current ratio")
    industry: str = Field(default="Technology", description="Industry sector")

class AssessRiskTool(BaseTool):
    name: str = "assess_risk"
    description: str = "Assess financial risk based on key ratios and industry benchmarks"
    args_schema: Type[BaseModel] = AssessRiskInput

    def _run(self, debt_to_equity: float = 0, current_ratio: float = 0, industry: str = "Technology") -> str:
        """Assess financial risk profile
        
        Args:
            debt_to_equity: Debt to equity ratio
            current_ratio: Current ratio (current assets / current liabilities)
            industry: Industry sector for benchmarking
            
        Returns:
            str: Risk assessment analysis
        """
        try:
            risk_factors = []
            risk_score = 0
            
            # Debt Risk Assessment
            if debt_to_equity > 2.0:
                risk_factors.append("HIGH DEBT RISK: Debt-to-equity ratio above 2.0 indicates high leverage")
                risk_score += 3
            elif debt_to_equity > 1.0:
                risk_factors.append("MODERATE DEBT RISK: Elevated debt levels")
                risk_score += 2
            else:
                risk_factors.append("LOW DEBT RISK: Conservative debt levels")
                risk_score += 1
                
            # Liquidity Risk Assessment
            if current_ratio < 1.0:
                risk_factors.append("HIGH LIQUIDITY RISK: Current ratio below 1.0")
                risk_score += 3
            elif current_ratio < 1.5:
                risk_factors.append("MODERATE LIQUIDITY RISK: Tight liquidity position")
                risk_score += 2
            else:
                risk_factors.append("GOOD LIQUIDITY: Adequate current ratio")
                risk_score += 1
                
            # Overall Risk Rating
            if risk_score <= 2:
                overall_risk = "LOW RISK"
            elif risk_score <= 4:
                overall_risk = "MODERATE RISK"
            else:
                overall_risk = "HIGH RISK"
                
            result = f"RISK ASSESSMENT - {overall_risk}\n"
            result += f"Industry: {industry}\n\n"
            result += "Risk Factors:\n"
            for factor in risk_factors:
                result += f"• {factor}\n"
                
            return result
            
        except Exception as e:
            return f"Error in risk assessment: {str(e)}"

## Creating investment recommendation tool
class InvestmentAnalysisInput(BaseModel):
    """Input schema for InvestmentAnalysis."""
    company_name: str = Field(..., description="Company name")
    current_price: float = Field(default=0, description="Current stock price")
    financial_health: str = Field(default="Good", description="Overall financial health assessment")

class InvestmentAnalysisTool(BaseTool):
    name: str = "investment_analysis"
    description: str = "Provide investment recommendations based on financial analysis"
    args_schema: Type[BaseModel] = InvestmentAnalysisInput

    def _run(self, company_name: str, current_price: float = 0, financial_health: str = "Good") -> str:
        """Generate investment recommendation
        
        Args:
            company_name: Name of the company
            current_price: Current stock price
            financial_health: Assessment of financial health
            
        Returns:
            str: Investment recommendation
        """
        try:
            recommendation = f"INVESTMENT ANALYSIS - {company_name}\n"
            recommendation += f"Current Price: ${current_price:.2f}\n\n"
            
            # Basic recommendation logic based on financial health
            if financial_health.lower() in ["excellent", "strong", "good"]:
                recommendation += "RECOMMENDATION: BUY/HOLD\n"
                recommendation += "• Strong financial fundamentals\n"
                recommendation += "• Good long-term growth prospects\n"
                recommendation += "• Suitable for conservative investors\n"
            elif financial_health.lower() in ["fair", "moderate"]:
                recommendation += "RECOMMENDATION: HOLD/CAUTIOUS\n"
                recommendation += "• Mixed financial indicators\n"
                recommendation += "• Requires close monitoring\n"
                recommendation += "• Suitable for experienced investors\n"
            else:
                recommendation += "RECOMMENDATION: AVOID/SELL\n"
                recommendation += "• Weak financial fundamentals\n"
                recommendation += "• High risk profile\n"
                recommendation += "• Not suitable for conservative investors\n"
                
            return recommendation
            
        except Exception as e:
            return f"Error in investment analysis: {str(e)}"

# Create instances of all tools
read_financial_document = ReadFinancialDocumentTool()
calculate_financial_metrics = CalculateFinancialMetricsTool()
assess_risk = AssessRiskTool()
investment_analysis = InvestmentAnalysisTool()