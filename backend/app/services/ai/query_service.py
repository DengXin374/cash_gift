"""Query Service for intelligent natural language queries.

This service uses the LLM to understand user queries about gift records
and generate natural language responses with structured data.

Requirements: 6.1, 6.2, 6.3
"""
import logging
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from typing import Optional, List, Dict, Any, Tuple
from enum import Enum

from app.services.ai.llm_service import LLMService, LLMServiceError


logger = logging.getLogger(__name__)


class QueryIntent(str, Enum):
    """Types of query intents."""
    TOTAL_STATS = "total_stats"  # 总收支统计
    CONTACT_STATS = "contact_stats"  # 特定联系人统计
    PERIOD_STATS = "period_stats"  # 时间段统计
    EVENT_STATS = "event_stats"  # 事件类型统计
    SEARCH_RECORDS = "search_records"  # 搜索记录
    BALANCE_CHECK = "balance_check"  # 余额查询
    UNKNOWN = "unknown"


# System prompt for query intent recognition
QUERY_SYSTEM_PROMPT = """你是一个礼金查询助手。你的任务是理解用户的查询意图并提取查询参数。

请分析用户的问题，识别查询意图和参数。

查询意图类型：
1. total_stats - 总收支统计（如"我一共收了多少礼金"）
2. contact_stats - 特定联系人统计（如"我和张三的人情账"）
3. period_stats - 时间段统计（如"去年随出去多少"）
4. event_stats - 事件类型统计（如"结婚随了多少礼"）
5. search_records - 搜索记录（如"找一下上个月的记录"）
6. balance_check - 余额查询（如"我现在是收多还是送多"）

请以JSON格式返回结果：
{
    "intent": "意图类型",
    "params": {
        "contact_name": "联系人姓名或null",
        "event_type": "事件类型或null",
        "direction": 1或-1或null,
        "start_date": "YYYY-MM-DD或null",
        "end_date": "YYYY-MM-DD或null",
        "year": 年份数字或null,
        "month": 月份数字或null
    },
    "confidence": 0.0到1.0之间的置信度
}"""


# System prompt for generating natural language responses
RESPONSE_SYSTEM_PROMPT = """你是一个礼金查询助手。根据查询结果生成友好、自然的回复。

回复要求：
1. 使用口语化的中文
2. 金额使用"元"作为单位
3. 如果有多条记录，简要概括
4. 如果没有数据，给出友好的提示
5. 回复要简洁，不超过100字

示例回复：
- "您与张三一共有3笔往来，目前您净支出200元。"
- "去年您一共随出去礼金8500元，收到礼金3200元，净支出5300元。"
- "没有找到相关记录哦，要不换个条件试试？"
"""


class QueryResult:
    """Result of a query operation."""
    
    def __init__(
        self,
        intent: QueryIntent,
        params: Dict[str, Any],
        answer: str,
        data: Optional[Dict[str, Any]] = None,
        records: Optional[List[Dict[str, Any]]] = None,
        confidence: float = 1.0,
    ):
        """Initialize query result.
        
        Args:
            intent: Identified query intent
            params: Extracted query parameters
            answer: Natural language answer
            data: Structured data (stats, totals, etc.)
            records: List of matching records
            confidence: Confidence score
        """
        self.intent = intent
        self.params = params
        self.answer = answer
        self.data = data or {}
        self.records = records or []
        self.confidence = confidence
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "intent": self.intent.value,
            "params": self.params,
            "answer": self.answer,
            "data": self.data,
            "records": self.records,
            "confidence": self.confidence,
        }


class QueryService:
    """Service for handling intelligent natural language queries.
    
    This service handles:
    - Query intent recognition
    - Parameter extraction
    - Natural language response generation
    
    Attributes:
        llm_service: LLM service instance for API calls
    """
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize query service.
        
        Args:
            llm_service: Optional LLM service instance
        """
        self.llm_service = llm_service or LLMService()
    
    async def parse_query(self, question: str) -> Tuple[QueryIntent, Dict[str, Any], float]:
        """Parse a natural language query to extract intent and parameters.
        
        Args:
            question: User's natural language question
            
        Returns:
            Tuple of (intent, params dict, confidence)
        """
        if not question or not question.strip():
            return QueryIntent.UNKNOWN, {}, 0.0
        
        # Check if LLM is configured
        if not self.llm_service.is_configured():
            # Fall back to rule-based parsing
            return self._parse_query_with_rules(question)
        
        try:
            return await self._parse_query_with_llm(question)
        except LLMServiceError as e:
            logger.warning(f"LLM query parsing failed, falling back to rules: {e}")
            return self._parse_query_with_rules(question)
    
    async def _parse_query_with_llm(
        self, question: str
    ) -> Tuple[QueryIntent, Dict[str, Any], float]:
        """Parse query using LLM.
        
        Args:
            question: User's question
            
        Returns:
            Tuple of (intent, params, confidence)
        """
        today = date.today()
        prompt = f"当前日期是{today.strftime('%Y年%m月%d日')}。\n\n请分析以下查询：\n{question}"
        
        try:
            result = await self.llm_service.generate_json(
                prompt=prompt,
                system_prompt=QUERY_SYSTEM_PROMPT,
                temperature=0.1,
            )
            
            intent_str = result.get("intent", "unknown")
            try:
                intent = QueryIntent(intent_str)
            except ValueError:
                intent = QueryIntent.UNKNOWN
            
            params = result.get("params", {})
            confidence = float(result.get("confidence", 0.5))
            
            return intent, params, confidence
            
        except LLMServiceError:
            raise
    
    def _parse_query_with_rules(
        self, question: str
    ) -> Tuple[QueryIntent, Dict[str, Any], float]:
        """Parse query using rule-based extraction (fallback).
        
        Args:
            question: User's question
            
        Returns:
            Tuple of (intent, params, confidence)
        """
        params: Dict[str, Any] = {}
        confidence = 0.5
        
        # Extract contact name
        contact_name = self._extract_contact_name(question)
        if contact_name:
            params["contact_name"] = contact_name
        
        # Extract event type
        event_type = self._extract_event_type(question)
        if event_type:
            params["event_type"] = event_type
        
        # Extract time period
        year, month, start_date, end_date = self._extract_time_period(question)
        if year:
            params["year"] = year
        if month:
            params["month"] = month
        if start_date:
            params["start_date"] = start_date.isoformat()
        if end_date:
            params["end_date"] = end_date.isoformat()
        
        # Extract direction
        direction = self._extract_direction(question)
        if direction:
            params["direction"] = direction
        
        # Determine intent based on extracted params and keywords
        intent = self._determine_intent(question, params)
        
        # Adjust confidence based on extracted params
        if params:
            confidence = min(0.7 + len(params) * 0.1, 0.9)
        
        return intent, params, confidence
    
    def _extract_contact_name(self, question: str) -> Optional[str]:
        """Extract contact name from question."""
        # Pattern for "和张三", "与张三", "张三的"
        patterns = [
            r'(?:和|与|跟)\s*([\u4e00-\u9fff]{2,3})',
            r'([\u4e00-\u9fff]{2,3})(?:的|那边)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, question)
            if match:
                name = match.group(1)
                # Filter out common non-name words
                if name not in ['今年', '去年', '今天', '昨天', '上个', '这个', '多少', '什么']:
                    return name
        
        return None
    
    def _extract_event_type(self, question: str) -> Optional[str]:
        """Extract event type from question."""
        event_keywords = {
            '结婚': ['结婚', '婚礼', '婚宴'],
            '满月': ['满月', '满月酒', '百日'],
            '生日': ['生日', '寿辰'],
            '乔迁': ['乔迁', '搬家', '新居'],
            '丧事': ['丧事', '白事', '葬礼'],
        }
        
        for event_type, keywords in event_keywords.items():
            for keyword in keywords:
                if keyword in question:
                    return event_type
        
        return None
    
    def _extract_time_period(
        self, question: str
    ) -> Tuple[Optional[int], Optional[int], Optional[date], Optional[date]]:
        """Extract time period from question.
        
        Returns:
            Tuple of (year, month, start_date, end_date)
        """
        today = date.today()
        year = None
        month = None
        start_date = None
        end_date = None
        
        # Check for relative time references
        if '今年' in question:
            year = today.year
            start_date = date(today.year, 1, 1)
            end_date = today
        elif '去年' in question:
            year = today.year - 1
            start_date = date(today.year - 1, 1, 1)
            end_date = date(today.year - 1, 12, 31)
        elif '前年' in question:
            year = today.year - 2
            start_date = date(today.year - 2, 1, 1)
            end_date = date(today.year - 2, 12, 31)
        elif '这个月' in question or '本月' in question:
            month = today.month
            start_date = date(today.year, today.month, 1)
            end_date = today
        elif '上个月' in question:
            if today.month == 1:
                month = 12
                start_date = date(today.year - 1, 12, 1)
                end_date = date(today.year - 1, 12, 31)
            else:
                month = today.month - 1
                start_date = date(today.year, today.month - 1, 1)
                # Last day of previous month
                end_date = date(today.year, today.month, 1) - timedelta(days=1)
        
        # Check for specific year
        year_match = re.search(r'(\d{4})年', question)
        if year_match:
            year = int(year_match.group(1))
            start_date = date(year, 1, 1)
            end_date = date(year, 12, 31)
        
        return year, month, start_date, end_date
    
    def _extract_direction(self, question: str) -> Optional[int]:
        """Extract direction from question."""
        income_keywords = ['收', '收到', '收入', '收了']
        expense_keywords = ['送', '随', '支出', '随出', '送出']
        
        for keyword in income_keywords:
            if keyword in question:
                return 1
        
        for keyword in expense_keywords:
            if keyword in question:
                return -1
        
        return None
    
    def _determine_intent(
        self, question: str, params: Dict[str, Any]
    ) -> QueryIntent:
        """Determine query intent based on question and params."""
        # Check for specific patterns
        if params.get("contact_name"):
            return QueryIntent.CONTACT_STATS
        
        if params.get("event_type"):
            return QueryIntent.EVENT_STATS
        
        if params.get("year") or params.get("month") or params.get("start_date"):
            return QueryIntent.PERIOD_STATS
        
        # Check for balance-related keywords
        balance_keywords = ['余额', '净', '差', '多还是少', '收多还是送多']
        for keyword in balance_keywords:
            if keyword in question:
                return QueryIntent.BALANCE_CHECK
        
        # Check for search keywords
        search_keywords = ['找', '搜', '查找', '哪些', '有哪些']
        for keyword in search_keywords:
            if keyword in question:
                return QueryIntent.SEARCH_RECORDS
        
        # Default to total stats
        if '一共' in question or '总共' in question or '多少' in question:
            return QueryIntent.TOTAL_STATS
        
        return QueryIntent.UNKNOWN
    
    async def generate_response(
        self,
        question: str,
        intent: QueryIntent,
        data: Dict[str, Any],
    ) -> str:
        """Generate natural language response for query results.
        
        Args:
            question: Original user question
            intent: Identified query intent
            data: Query result data
            
        Returns:
            Natural language response string
        """
        # Check if LLM is configured
        if not self.llm_service.is_configured():
            return self._generate_response_with_rules(intent, data)
        
        try:
            return await self._generate_response_with_llm(question, intent, data)
        except LLMServiceError as e:
            logger.warning(f"LLM response generation failed: {e}")
            return self._generate_response_with_rules(intent, data)
    
    async def _generate_response_with_llm(
        self,
        question: str,
        intent: QueryIntent,
        data: Dict[str, Any],
    ) -> str:
        """Generate response using LLM."""
        prompt = f"""用户问题：{question}

查询结果数据：
{self._format_data_for_prompt(data)}

请根据以上数据生成友好的回复。"""
        
        try:
            return await self.llm_service.generate_text(
                prompt=prompt,
                system_prompt=RESPONSE_SYSTEM_PROMPT,
                temperature=0.7,
                max_tokens=200,
            )
        except LLMServiceError:
            raise
    
    def _format_data_for_prompt(self, data: Dict[str, Any]) -> str:
        """Format data dict for LLM prompt."""
        lines = []
        for key, value in data.items():
            if value is not None:
                lines.append(f"- {key}: {value}")
        return "\n".join(lines) if lines else "无数据"
    
    def _generate_response_with_rules(
        self,
        intent: QueryIntent,
        data: Dict[str, Any],
    ) -> str:
        """Generate response using rule-based templates."""
        total_income = data.get("total_income", 0)
        total_expense = data.get("total_expense", 0)
        net_balance = data.get("net_balance", total_income - total_expense)
        record_count = data.get("record_count", 0)
        contact_name = data.get("contact_name")
        period = data.get("period", "")
        
        if record_count == 0:
            return "没有找到相关记录哦，要不换个条件试试？"
        
        if intent == QueryIntent.CONTACT_STATS and contact_name:
            if net_balance > 0:
                return f"您与{contact_name}一共有{record_count}笔往来，目前{contact_name}净欠您{net_balance}元。"
            elif net_balance < 0:
                return f"您与{contact_name}一共有{record_count}笔往来，目前您净支出{abs(net_balance)}元。"
            else:
                return f"您与{contact_name}一共有{record_count}笔往来，目前收支持平。"
        
        if intent == QueryIntent.PERIOD_STATS and period:
            return f"{period}您一共收到礼金{total_income}元，随出礼金{total_expense}元，净{'收入' if net_balance >= 0 else '支出'}{abs(net_balance)}元。"
        
        if intent == QueryIntent.BALANCE_CHECK:
            if net_balance > 0:
                return f"目前您净收入{net_balance}元，收到的比送出的多。"
            elif net_balance < 0:
                return f"目前您净支出{abs(net_balance)}元，送出的比收到的多。"
            else:
                return "目前您的礼金收支持平。"
        
        # Default response
        return f"共有{record_count}条记录，总收入{total_income}元，总支出{total_expense}元。"
