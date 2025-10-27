"""
Financial Ratio Calculator
Calculates various financial ratios from financial statements
"""
import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)


class RatioCalculator:
    """Calculate financial ratios from financial statements"""

    async def calculate_ratios(self, financial_data: Dict[str, Any]) -> Dict[str, Dict[str, float]]:
        """
        Calculate all financial ratios

        Args:
            financial_data: Dictionary containing financial statements

        Returns:
            Dictionary of ratio categories
        """
        try:
            ratios = {
                'profitability': self._calculate_profitability_ratios(financial_data),
                'valuation': self._calculate_valuation_ratios(financial_data),
                'liquidity': self._calculate_liquidity_ratios(financial_data),
                'leverage': self._calculate_leverage_ratios(financial_data),
                'efficiency': self._calculate_efficiency_ratios(financial_data),
                'growth': self._calculate_growth_ratios(financial_data)
            }

            return ratios

        except Exception as e:
            logger.error(f"Error calculating ratios: {str(e)}")
            raise

    def _calculate_profitability_ratios(self, data: Dict) -> Dict[str, float]:
        """Calculate profitability ratios"""
        ratios = {}

        try:
            # Extract data
            revenue = self._safe_get(data, 'revenue', 'totalRevenue')
            net_income = self._safe_get(data, 'netIncome', 'Net Income')
            operating_income = self._safe_get(data, 'operatingIncome', 'Operating Income')
            total_assets = self._safe_get(data, 'totalAssets', 'Total Assets')
            shareholders_equity = self._safe_get(data, 'shareholdersEquity', 'Total Equity')
            invested_capital = total_assets - self._safe_get(data, 'currentLiabilities', 'Current Liabilities', 0)

            # ROE (Return on Equity)
            if shareholders_equity and shareholders_equity != 0:
                ratios['roe'] = (net_income / shareholders_equity) * 100

            # ROA (Return on Assets)
            if total_assets and total_assets != 0:
                ratios['roa'] = (net_income / total_assets) * 100

            # Net Profit Margin
            if revenue and revenue != 0:
                ratios['net_margin'] = (net_income / revenue) * 100

            # Operating Margin
            if revenue and revenue != 0:
                ratios['operating_margin'] = (operating_income / revenue) * 100

            # ROIC (Return on Invested Capital)
            if invested_capital and invested_capital != 0:
                ratios['roic'] = (operating_income / invested_capital) * 100

            # Gross Margin
            gross_profit = self._safe_get(data, 'grossProfit', 'Gross Profit', 0)
            if revenue and revenue != 0:
                ratios['gross_margin'] = (gross_profit / revenue) * 100

        except Exception as e:
            logger.error(f"Error calculating profitability ratios: {str(e)}")

        return ratios

    def _calculate_valuation_ratios(self, data: Dict) -> Dict[str, float]:
        """Calculate valuation ratios"""
        ratios = {}

        try:
            market_cap = self._safe_get(data, 'marketCap', 'MarketCapitalization', 0)
            stock_price = self._safe_get(data, 'price', 'currentPrice', 0)
            shares_outstanding = self._safe_get(data, 'sharesOutstanding', 'SharesOutstanding', 0)
            eps = self._safe_get(data, 'eps', 'EPS', 0)
            book_value_per_share = self._safe_get(data, 'bookValue', 'BookValue', 0)
            revenue = self._safe_get(data, 'revenue', 'totalRevenue', 0)
            earnings_growth = self._safe_get(data, 'earningsGrowth', 0)

            # P/E Ratio
            if eps and eps != 0:
                ratios['pe_ratio'] = stock_price / eps

            # Forward P/E
            forward_eps = self._safe_get(data, 'forwardEps', 'forwardPE', 0)
            if forward_eps and forward_eps != 0:
                ratios['forward_pe'] = stock_price / forward_eps

            # PEG Ratio
            if 'pe_ratio' in ratios and earnings_growth and earnings_growth != 0:
                ratios['peg_ratio'] = ratios['pe_ratio'] / (earnings_growth * 100)

            # P/B Ratio
            if book_value_per_share and book_value_per_share != 0:
                ratios['pb_ratio'] = stock_price / book_value_per_share

            # P/S Ratio
            if shares_outstanding and shares_outstanding != 0:
                sales_per_share = revenue / shares_outstanding
                if sales_per_share != 0:
                    ratios['ps_ratio'] = stock_price / sales_per_share

            # EV/EBITDA
            ebitda = self._safe_get(data, 'ebitda', 'EBITDA', 0)
            total_debt = self._safe_get(data, 'totalDebt', 'Total Debt', 0)
            cash = self._safe_get(data, 'cash', 'Cash And Cash Equivalents', 0)
            enterprise_value = market_cap + total_debt - cash

            if ebitda and ebitda != 0:
                ratios['ev_ebitda'] = enterprise_value / ebitda

        except Exception as e:
            logger.error(f"Error calculating valuation ratios: {str(e)}")

        return ratios

    def _calculate_liquidity_ratios(self, data: Dict) -> Dict[str, float]:
        """Calculate liquidity ratios"""
        ratios = {}

        try:
            current_assets = self._safe_get(data, 'currentAssets', 'Total Current Assets', 0)
            current_liabilities = self._safe_get(data, 'currentLiabilities', 'Current Liabilities', 0)
            cash = self._safe_get(data, 'cash', 'Cash And Cash Equivalents', 0)
            inventory = self._safe_get(data, 'inventory', 'Inventory', 0)

            # Current Ratio
            if current_liabilities and current_liabilities != 0:
                ratios['current_ratio'] = current_assets / current_liabilities

            # Quick Ratio (Acid Test)
            if current_liabilities and current_liabilities != 0:
                quick_assets = current_assets - inventory
                ratios['quick_ratio'] = quick_assets / current_liabilities

            # Cash Ratio
            if current_liabilities and current_liabilities != 0:
                ratios['cash_ratio'] = cash / current_liabilities

        except Exception as e:
            logger.error(f"Error calculating liquidity ratios: {str(e)}")

        return ratios

    def _calculate_leverage_ratios(self, data: Dict) -> Dict[str, float]:
        """Calculate leverage/solvency ratios"""
        ratios = {}

        try:
            total_debt = self._safe_get(data, 'totalDebt', 'Total Debt', 0)
            total_assets = self._safe_get(data, 'totalAssets', 'Total Assets', 0)
            shareholders_equity = self._safe_get(data, 'shareholdersEquity', 'Total Equity', 0)
            operating_income = self._safe_get(data, 'operatingIncome', 'Operating Income', 0)
            interest_expense = self._safe_get(data, 'interestExpense', 'Interest Expense', 0)

            # Debt-to-Equity
            if shareholders_equity and shareholders_equity != 0:
                ratios['debt_to_equity'] = total_debt / shareholders_equity

            # Debt-to-Assets
            if total_assets and total_assets != 0:
                ratios['debt_to_assets'] = total_debt / total_assets

            # Interest Coverage
            if interest_expense and interest_expense != 0:
                ratios['interest_coverage'] = operating_income / interest_expense

            # Equity Multiplier
            if shareholders_equity and shareholders_equity != 0:
                ratios['equity_multiplier'] = total_assets / shareholders_equity

        except Exception as e:
            logger.error(f"Error calculating leverage ratios: {str(e)}")

        return ratios

    def _calculate_efficiency_ratios(self, data: Dict) -> Dict[str, float]:
        """Calculate efficiency/activity ratios"""
        ratios = {}

        try:
            revenue = self._safe_get(data, 'revenue', 'totalRevenue', 0)
            total_assets = self._safe_get(data, 'totalAssets', 'Total Assets', 0)
            inventory = self._safe_get(data, 'inventory', 'Inventory', 0)
            cogs = self._safe_get(data, 'costOfRevenue', 'Cost Of Revenue', 0)
            accounts_receivable = self._safe_get(data, 'receivables', 'Net Receivables', 0)

            # Asset Turnover
            if total_assets and total_assets != 0:
                ratios['asset_turnover'] = revenue / total_assets

            # Inventory Turnover
            if inventory and inventory != 0:
                ratios['inventory_turnover'] = cogs / inventory

            # Receivables Turnover
            if accounts_receivable and accounts_receivable != 0:
                ratios['receivables_turnover'] = revenue / accounts_receivable
                ratios['days_sales_outstanding'] = 365 / ratios['receivables_turnover']

        except Exception as e:
            logger.error(f"Error calculating efficiency ratios: {str(e)}")

        return ratios

    def _calculate_growth_ratios(self, data: Dict) -> Dict[str, float]:
        """Calculate growth rates"""
        ratios = {}

        try:
            # Get historical data if available
            revenue_current = self._safe_get(data, 'revenue', 'totalRevenue', 0)
            revenue_previous = self._safe_get(data, 'revenuePrevious', 0)

            earnings_current = self._safe_get(data, 'netIncome', 'Net Income', 0)
            earnings_previous = self._safe_get(data, 'netIncomePrevious', 0)

            eps_current = self._safe_get(data, 'eps', 'EPS', 0)
            eps_previous = self._safe_get(data, 'epsPrevious', 0)

            # Revenue Growth
            if revenue_previous and revenue_previous != 0:
                ratios['revenue_growth'] = ((revenue_current - revenue_previous) / revenue_previous) * 100

            # Earnings Growth
            if earnings_previous and earnings_previous != 0:
                ratios['earnings_growth'] = ((earnings_current - earnings_previous) / earnings_previous) * 100

            # EPS Growth
            if eps_previous and eps_previous != 0:
                ratios['eps_growth'] = ((eps_current - eps_previous) / eps_previous) * 100

        except Exception as e:
            logger.error(f"Error calculating growth ratios: {str(e)}")

        return ratios

    def _safe_get(self, data: Dict, *keys, default=0) -> float:
        """Safely get nested dictionary values"""
        for key in keys:
            try:
                value = data.get(key)
                if value is not None:
                    return float(value)
            except (ValueError, TypeError):
                continue
        return default
