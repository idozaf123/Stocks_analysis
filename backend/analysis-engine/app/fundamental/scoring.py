"""
Fundamental Scoring System
Generates an overall fundamental score and recommendation
"""
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class FundamentalScorer:
    """Score companies based on fundamental metrics"""

    def __init__(self):
        self.weights = {
            'profitability': 0.25,
            'valuation': 0.20,
            'liquidity': 0.15,
            'leverage': 0.15,
            'efficiency': 0.10,
            'growth': 0.15
        }

    async def calculate_score(
        self,
        symbol: str,
        financial_data: Dict[str, Any],
        ratios: Dict[str, Dict[str, float]]
    ) -> Dict[str, Any]:
        """
        Calculate fundamental score

        Args:
            symbol: Stock symbol
            financial_data: Financial statement data
            ratios: Calculated financial ratios

        Returns:
            Dictionary with score, grade, and analysis
        """
        try:
            # Score each category
            category_scores = {
                'profitability': self._score_profitability(ratios.get('profitability', {})),
                'valuation': self._score_valuation(ratios.get('valuation', {})),
                'liquidity': self._score_liquidity(ratios.get('liquidity', {})),
                'leverage': self._score_leverage(ratios.get('leverage', {})),
                'efficiency': self._score_efficiency(ratios.get('efficiency', {})),
                'growth': self._score_growth(ratios.get('growth', {}))
            }

            # Calculate weighted overall score
            overall_score = 0
            for category, score in category_scores.items():
                overall_score += score * self.weights[category]

            overall_score = int(overall_score)

            # Generate grade
            grade = self._score_to_grade(overall_score)

            # Identify strengths and weaknesses
            strengths = []
            weaknesses = []

            for category, score in category_scores.items():
                if score >= 80:
                    strengths.append(self._get_strength_message(category, score))
                elif score <= 40:
                    weaknesses.append(self._get_weakness_message(category, score))

            # Generate recommendation
            recommendation = self._generate_recommendation(overall_score, category_scores)

            return {
                'score': overall_score,
                'grade': grade,
                'category_scores': category_scores,
                'strengths': strengths,
                'weaknesses': weaknesses,
                'recommendation': recommendation
            }

        except Exception as e:
            logger.error(f"Error calculating score: {str(e)}")
            raise

    def _score_profitability(self, ratios: Dict[str, float]) -> float:
        """Score profitability metrics (0-100)"""
        score = 50  # Base score

        try:
            roe = ratios.get('roe', 0)
            roa = ratios.get('roa', 0)
            net_margin = ratios.get('net_margin', 0)
            operating_margin = ratios.get('operating_margin', 0)

            # ROE scoring
            if roe > 20:
                score += 15
            elif roe > 15:
                score += 10
            elif roe > 10:
                score += 5
            elif roe < 0:
                score -= 15

            # Net Margin scoring
            if net_margin > 20:
                score += 15
            elif net_margin > 15:
                score += 10
            elif net_margin > 10:
                score += 5
            elif net_margin < 0:
                score -= 15

            # Operating Margin scoring
            if operating_margin > 20:
                score += 10
            elif operating_margin > 15:
                score += 5
            elif operating_margin < 0:
                score -= 10

            # ROA scoring
            if roa > 10:
                score += 10
            elif roa > 5:
                score += 5
            elif roa < 0:
                score -= 10

        except Exception as e:
            logger.error(f"Error scoring profitability: {str(e)}")

        return max(0, min(100, score))

    def _score_valuation(self, ratios: Dict[str, float]) -> float:
        """Score valuation metrics (0-100)"""
        score = 50  # Base score

        try:
            pe_ratio = ratios.get('pe_ratio', 0)
            peg_ratio = ratios.get('peg_ratio', 0)
            pb_ratio = ratios.get('pb_ratio', 0)
            ps_ratio = ratios.get('ps_ratio', 0)

            # P/E scoring (lower is better, generally)
            if pe_ratio > 0:
                if pe_ratio < 15:
                    score += 20
                elif pe_ratio < 20:
                    score += 15
                elif pe_ratio < 25:
                    score += 10
                elif pe_ratio > 40:
                    score -= 15

            # PEG scoring
            if peg_ratio > 0:
                if peg_ratio < 1:
                    score += 15
                elif peg_ratio < 2:
                    score += 10
                elif peg_ratio > 3:
                    score -= 10

            # P/B scoring
            if pb_ratio > 0:
                if pb_ratio < 1.5:
                    score += 10
                elif pb_ratio < 3:
                    score += 5
                elif pb_ratio > 5:
                    score -= 10

            # P/S scoring
            if ps_ratio > 0:
                if ps_ratio < 2:
                    score += 5
                elif ps_ratio > 10:
                    score -= 5

        except Exception as e:
            logger.error(f"Error scoring valuation: {str(e)}")

        return max(0, min(100, score))

    def _score_liquidity(self, ratios: Dict[str, float]) -> float:
        """Score liquidity metrics (0-100)"""
        score = 50

        try:
            current_ratio = ratios.get('current_ratio', 0)
            quick_ratio = ratios.get('quick_ratio', 0)
            cash_ratio = ratios.get('cash_ratio', 0)

            # Current Ratio (ideal: 1.5-3.0)
            if 1.5 <= current_ratio <= 3.0:
                score += 20
            elif 1.0 <= current_ratio < 1.5:
                score += 10
            elif current_ratio < 1.0:
                score -= 20

            # Quick Ratio (ideal: > 1.0)
            if quick_ratio > 1.5:
                score += 15
            elif quick_ratio > 1.0:
                score += 10
            elif quick_ratio < 0.5:
                score -= 15

            # Cash Ratio
            if cash_ratio > 0.5:
                score += 15
            elif cash_ratio > 0.3:
                score += 10
            elif cash_ratio < 0.1:
                score -= 10

        except Exception as e:
            logger.error(f"Error scoring liquidity: {str(e)}")

        return max(0, min(100, score))

    def _score_leverage(self, ratios: Dict[str, float]) -> float:
        """Score leverage metrics (0-100)"""
        score = 50

        try:
            debt_to_equity = ratios.get('debt_to_equity', 0)
            debt_to_assets = ratios.get('debt_to_assets', 0)
            interest_coverage = ratios.get('interest_coverage', 0)

            # Debt-to-Equity (lower is better)
            if debt_to_equity < 0.5:
                score += 20
            elif debt_to_equity < 1.0:
                score += 15
            elif debt_to_equity < 2.0:
                score += 5
            elif debt_to_equity > 3.0:
                score -= 20

            # Debt-to-Assets
            if debt_to_assets < 0.3:
                score += 15
            elif debt_to_assets < 0.5:
                score += 10
            elif debt_to_assets > 0.7:
                score -= 15

            # Interest Coverage (higher is better)
            if interest_coverage > 10:
                score += 15
            elif interest_coverage > 5:
                score += 10
            elif interest_coverage > 2:
                score += 5
            elif interest_coverage < 1.5:
                score -= 20

        except Exception as e:
            logger.error(f"Error scoring leverage: {str(e)}")

        return max(0, min(100, score))

    def _score_efficiency(self, ratios: Dict[str, float]) -> float:
        """Score efficiency metrics (0-100)"""
        score = 50

        try:
            asset_turnover = ratios.get('asset_turnover', 0)
            inventory_turnover = ratios.get('inventory_turnover', 0)

            # Asset Turnover (higher is better)
            if asset_turnover > 1.5:
                score += 25
            elif asset_turnover > 1.0:
                score += 15
            elif asset_turnover > 0.5:
                score += 5
            elif asset_turnover < 0.3:
                score -= 10

            # Inventory Turnover
            if inventory_turnover > 10:
                score += 25
            elif inventory_turnover > 6:
                score += 15
            elif inventory_turnover > 4:
                score += 5
            elif inventory_turnover < 2:
                score -= 10

        except Exception as e:
            logger.error(f"Error scoring efficiency: {str(e)}")

        return max(0, min(100, score))

    def _score_growth(self, ratios: Dict[str, float]) -> float:
        """Score growth metrics (0-100)"""
        score = 50

        try:
            revenue_growth = ratios.get('revenue_growth', 0)
            earnings_growth = ratios.get('earnings_growth', 0)
            eps_growth = ratios.get('eps_growth', 0)

            # Revenue Growth
            if revenue_growth > 20:
                score += 20
            elif revenue_growth > 10:
                score += 15
            elif revenue_growth > 5:
                score += 10
            elif revenue_growth < 0:
                score -= 15

            # Earnings Growth
            if earnings_growth > 20:
                score += 15
            elif earnings_growth > 10:
                score += 10
            elif earnings_growth > 5:
                score += 5
            elif earnings_growth < 0:
                score -= 15

            # EPS Growth
            if eps_growth > 20:
                score += 15
            elif eps_growth > 10:
                score += 10
            elif eps_growth > 5:
                score += 5
            elif eps_growth < 0:
                score -= 10

        except Exception as e:
            logger.error(f"Error scoring growth: {str(e)}")

        return max(0, min(100, score))

    def _score_to_grade(self, score: int) -> str:
        """Convert score to letter grade"""
        if score >= 90:
            return 'A+'
        elif score >= 85:
            return 'A'
        elif score >= 80:
            return 'A-'
        elif score >= 75:
            return 'B+'
        elif score >= 70:
            return 'B'
        elif score >= 65:
            return 'B-'
        elif score >= 60:
            return 'C+'
        elif score >= 55:
            return 'C'
        elif score >= 50:
            return 'C-'
        elif score >= 40:
            return 'D'
        else:
            return 'F'

    def _generate_recommendation(
        self,
        score: int,
        category_scores: Dict[str, float]
    ) -> str:
        """Generate buy/sell recommendation"""
        if score >= 80:
            return 'strong_buy'
        elif score >= 70:
            return 'buy'
        elif score >= 50:
            return 'hold'
        elif score >= 40:
            return 'sell'
        else:
            return 'strong_sell'

    def _get_strength_message(self, category: str, score: float) -> str:
        """Get strength description"""
        messages = {
            'profitability': 'Strong profitability metrics with excellent margins',
            'valuation': 'Attractive valuation compared to peers',
            'liquidity': 'Strong liquidity position with solid cash reserves',
            'leverage': 'Conservative debt levels with manageable leverage',
            'efficiency': 'Efficient asset utilization and operations',
            'growth': 'Strong growth trajectory across key metrics'
        }
        return messages.get(category, f'Strong {category}')

    def _get_weakness_message(self, category: str, score: float) -> str:
        """Get weakness description"""
        messages = {
            'profitability': 'Concerning profitability metrics, low or negative margins',
            'valuation': 'Potentially overvalued relative to fundamentals',
            'liquidity': 'Weak liquidity position, potential cash flow concerns',
            'leverage': 'High debt levels present significant risk',
            'efficiency': 'Inefficient operations, poor asset utilization',
            'growth': 'Declining or stagnant growth across key metrics'
        }
        return messages.get(category, f'Weak {category}')
