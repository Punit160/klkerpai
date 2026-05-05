"""Insights extraction from data"""

from typing import List, Dict, Any, Optional, Tuple
from statistics import mean, median
from app.utils.logger import get_logger

logger = get_logger(__name__)


class InsightAnalyzer:
    """Extract insights and patterns from database results"""
    
    @staticmethod
    def analyze_numeric_column(values: List[Any]) -> Dict[str, Any]:
        """
        Analyze a numeric column for insights
        
        Args:
            values: List of numeric values
        
        Returns:
            Dictionary with statistics
        """
        numeric_values = [v for v in values if isinstance(v, (int, float)) and v is not None]
        
        if not numeric_values:
            return {}
        
        return {
            "count": len(numeric_values),
            "min": min(numeric_values),
            "max": max(numeric_values),
            "avg": mean(numeric_values),
            "median": median(numeric_values),
            "sum": sum(numeric_values)
        }
    
    @staticmethod
    def extract_top_values(
        data: List[Dict[str, Any]],
        column: str,
        limit: int = 3
    ) -> List[Tuple[Any, Any]]:
        """
        Extract top N values by frequency or amount
        
        Args:
            data: List of records
            column: Column name to analyze
            limit: Number of top items to return
        
        Returns:
            List of (value, count/sum) tuples
        """
        if not data or column not in data[0]:
            return []
        
        # Count occurrences
        counts = {}
        for row in data:
            val = row[column]
            counts[val] = counts.get(val, 0) + 1
        
        # Sort by count
        sorted_items = sorted(counts.items(), key=lambda x: x[1], reverse=True)
        return sorted_items[:limit]
    
    @staticmethod
    def generate_insights(
        query: str,
        data: List[Dict[str, Any]],
        total_count: int
    ) -> List[str]:
        """
        Generate insights from data
        
        Args:
            query: Original query
            data: Result data
            total_count: Total records
        
        Returns:
            List of insight strings
        """
        insights = []
        
        if not data:
            return insights
        
        query_lower = query.lower()
        columns = list(data[0].keys())
        
        # Check for aggregation queries
        if any(agg in query_lower for agg in ["top", "most", "highest", "lowest", "average"]):
            insights.extend(InsightAnalyzer._analyze_top_queries(data, query))
        
        # Check for count queries
        if "count" in query_lower or "how many" in query_lower:
            if total_count > 0:
                insights.append(f"Found {total_count} records total")
        
        # Analyze numeric columns
        for col in columns:
            values = [row.get(col) for row in data]
            
            # Check if numeric
            if any(isinstance(v, (int, float)) for v in values):
                stats = InsightAnalyzer.analyze_numeric_column(values)
                if stats:
                    insights.extend(InsightAnalyzer._format_numeric_insights(col, stats, query))
        
        return insights[:3]  # Limit to top 3 insights
    
    @staticmethod
    def _analyze_top_queries(data: List[Dict[str, Any]], query: str) -> List[str]:
        """Analyze 'top X' type queries"""
        insights = []
        
        if not data:
            return insights
        
        # Find numeric columns for ranking
        first_row = data[0]
        numeric_cols = [
            col for col, val in first_row.items()
            if isinstance(val, (int, float))
        ]
        
        if numeric_cols:
            col = numeric_cols[0]
            values = [row[col] for row in data]
            numeric_values = [v for v in values if isinstance(v, (int, float))]
            
            if numeric_values:
                top_val = max(numeric_values)
                insights.append(f"🔝 Top {col}: {top_val}")
        
        return insights
    
    @staticmethod
    def _format_numeric_insights(col: str, stats: Dict[str, Any], query: str) -> List[str]:
        """Format insights from numeric columns"""
        insights = []
        
        if "average" in query.lower() or "avg" in query.lower():
            insights.append(f"📊 Average {col}: {stats['avg']:.2f}")
        elif "total" in query.lower() or "sum" in query.lower():
            insights.append(f"💰 Total {col}: {stats['sum']:.2f}")
        else:
            # Show range
            insights.append(f"📈 {col} ranges from {stats['min']} to {stats['max']}")
        
        return insights


class ConversationalResponse:
    """Build conversational responses"""
    
    @staticmethod
    def build_response(
        query: str,
        data: Optional[List[Dict[str, Any]]] = None,
        total_count: int = 0,
        insights: Optional[List[str]] = None
    ) -> str:
        """
        Build complete conversational response
        
        Args:
            query: Original query
            data: Results
            total_count: Total records
            insights: Extracted insights
        
        Returns:
            Natural language response
        """
        if data is None or len(data) == 0:
            return ConversationalResponse._no_results_response(query)
        
        response_parts = []
        
        # Opening statement
        response_parts.append(ConversationalResponse._opening_statement(query, total_count, len(data)))
        
        # Data summary
        response_parts.append(ConversationalResponse._format_data_summary(data))
        
        # Insights
        if insights:
            response_parts.append("\n**Key Insights:**")
            for insight in insights:
                response_parts.append(f"• {insight}")
        
        return "\n\n".join(response_parts)
    
    @staticmethod
    def _opening_statement(query: str, total_count: int, shown_count: int) -> str:
        """Build opening statement"""
        if total_count == 0:
            return f"I searched for '{query}' but didn't find any matching records."
        
        if shown_count == 1:
            return f"Found **1 record** for '{query}':"
        
        if total_count == shown_count:
            return f"Found **{total_count} records** for '{query}':"
        
        return f"Found **{total_count} records** for '{query}' (showing {shown_count}):"
    
    @staticmethod
    def _format_data_summary(data: List[Dict[str, Any]]) -> str:
        """Format data as readable summary"""
        if not data:
            return ""
        
        summary_parts = []
        
        for i, row in enumerate(data[:5], 1):
            row_text = ConversationalResponse._format_row(row)
            summary_parts.append(f"**{i}.** {row_text}")
        
        result = "\n".join(summary_parts)
        
        if len(data) > 5:
            result += f"\n\n*... and {len(data) - 5} more records*"
        
        return result
    
    @staticmethod
    def _format_row(row: Dict[str, Any]) -> str:
        """Format a single row nicely"""
        items = []
        
        for col, val in row.items():
            # Format value based on type
            if isinstance(val, float):
                val = f"{val:.2f}"
            elif isinstance(val, bool):
                val = "Yes" if val else "No"
            elif val is None:
                val = "-"
            
            items.append(f"{col}: {val}")
        
        return " • ".join(items)
    
    @staticmethod
    def _no_results_response(query: str) -> str:
        """Response when no results found"""
        return f"❌ I searched for '{query}' but didn't find any matching records.\n\n**Try:**\n• Using different keywords\n• Checking the spelling\n• Being less specific"


def get_insights(
    query: str,
    data: List[Dict[str, Any]],
    total_count: int
) -> List[str]:
    """
    Get insights from data
    
    Args:
        query: Original query
        data: Result data
        total_count: Total records
    
    Returns:
        List of insights
    """
    return InsightAnalyzer.generate_insights(query, data, total_count)


def build_conversational_response(
    query: str,
    data: Optional[List[Dict[str, Any]]] = None,
    total_count: int = 0,
    insights: Optional[List[str]] = None
) -> str:
    """
    Build conversational response
    
    Args:
        query: Original query
        data: Results
        total_count: Total records
        insights: Optional pre-calculated insights
    
    Returns:
        Natural language response
    """
    # Generate insights if not provided
    if insights is None and data:
        insights = get_insights(query, data, total_count)
    
    return ConversationalResponse.build_response(query, data, total_count, insights)
