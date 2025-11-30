"""Parser Service for natural language to structured data conversion.

This service uses the LLM to parse natural language descriptions of gift
transactions into structured ParsedRecord objects.

Requirements: 2.1, 2.2, 2.3
"""
import logging
import re
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from typing import Optional, List, Dict, Any, Tuple

from app.services.ai.llm_service import LLMService, LLMServiceError
from app.schemas.ledger import ParsedRecord, ParseTextResponse


logger = logging.getLogger(__name__)


# System prompt for parsing gift records
PARSE_SYSTEM_PROMPT = """你是一个礼金记录解析助手。你的任务是从用户的自然语言描述中提取礼金记录信息。

请从用户输入中提取以下字段：
1. contact_name (姓名): 礼金往来对象的姓名
2. direction (方向): 1表示收入（收礼），-1表示支出（送礼/随礼）
3. amount (金额): 礼金金额，必须是正数
4. event_type (事件类型): 如结婚、满月、生日、乔迁、丧事、升学、开业等
5. event_date (日期): 事件发生日期，格式为YYYY-MM-DD
6. remark (备注): 其他补充信息，可选

判断方向的规则：
- 如果描述中包含"收到"、"收了"、"给我"、"送我"等，direction为1（收入）
- 如果描述中包含"给"、"送"、"随"、"随礼"、"随了"等，direction为-1（支出）
- 默认为-1（支出），因为大多数记录是送礼

日期解析规则：
- "今天"、"今日" -> 当前日期
- "昨天"、"昨日" -> 当前日期-1天
- "前天" -> 当前日期-2天
- "上周"、"上星期" -> 当前日期-7天
- "上个月" -> 当前日期-30天
- "去年" -> 当前日期-365天
- 具体日期如"1月15日"、"2025年1月15日" -> 解析为具体日期

请以JSON格式返回结果，包含以下字段：
{
    "contact_name": "姓名或null",
    "direction": 1或-1,
    "amount": 金额数字或null,
    "event_type": "事件类型或null",
    "event_date": "YYYY-MM-DD格式日期或null",
    "remark": "备注或null",
    "confidence": 0.0到1.0之间的置信度
}

如果某个必填字段（contact_name, amount）无法提取，将其设为null。
置信度根据提取的完整性和确定性来判断：
- 所有字段都能明确提取：0.9-1.0
- 大部分字段能提取但有些不确定：0.7-0.9
- 只能提取部分字段：0.5-0.7
- 信息非常模糊：0.3-0.5"""


class ParserService:
    """Service for parsing natural language into structured gift records.
    
    This service handles:
    - Natural language text parsing using LLM
    - Date normalization and validation
    - Missing field detection
    - Confidence scoring
    
    Attributes:
        llm_service: LLM service instance for API calls
    """
    
    # Required fields that must be present for a valid record
    REQUIRED_FIELDS = ["contact_name", "amount"]
    
    # Valid event types
    VALID_EVENT_TYPES = [
        "结婚", "满月", "生日", "乔迁", "丧事", 
        "升学", "开业", "寿宴", "其他"
    ]
    
    def __init__(self, llm_service: Optional[LLMService] = None):
        """Initialize parser service.
        
        Args:
            llm_service: Optional LLM service instance (creates new if not provided)
        """
        self.llm_service = llm_service or LLMService()
    
    async def parse_text(self, text: str) -> ParseTextResponse:
        """Parse natural language text into a structured gift record.
        
        Args:
            text: Natural language description of a gift transaction
            
        Returns:
            ParseTextResponse with parsed data, confidence, and missing fields
        """
        if not text or not text.strip():
            return ParseTextResponse(
                success=False,
                data=None,
                confidence=0.0,
                missing_fields=["text"],
            )
        
        # Check if LLM is configured
        if not self.llm_service.is_configured():
            # Fall back to rule-based parsing
            return await self._parse_with_rules(text)
        
        try:
            # Use LLM for parsing
            return await self._parse_with_llm(text)
        except LLMServiceError as e:
            logger.warning(f"LLM parsing failed, falling back to rules: {e}")
            return await self._parse_with_rules(text)
    
    async def _parse_with_llm(self, text: str) -> ParseTextResponse:
        """Parse text using LLM.
        
        Args:
            text: Natural language text to parse
            
        Returns:
            ParseTextResponse with parsed data
        """
        # Add current date context to the prompt
        today = date.today()
        prompt = f"当前日期是{today.strftime('%Y年%m月%d日')}。\n\n请解析以下礼金记录描述：\n{text}"
        
        try:
            result = await self.llm_service.generate_json(
                prompt=prompt,
                system_prompt=PARSE_SYSTEM_PROMPT,
                temperature=0.1,  # Low temperature for more deterministic output
            )
            
            return self._process_llm_result(result)
            
        except LLMServiceError as e:
            logger.error(f"LLM parsing error: {e}")
            raise
    
    def _process_llm_result(self, result: Dict[str, Any]) -> ParseTextResponse:
        """Process LLM parsing result into ParseTextResponse.
        
        Args:
            result: Raw LLM JSON response
            
        Returns:
            ParseTextResponse with validated data
        """
        missing_fields = []
        
        # Extract and validate fields
        contact_name = result.get("contact_name")
        if not contact_name:
            missing_fields.append("contact_name")
        
        amount_raw = result.get("amount")
        amount = None
        if amount_raw is not None:
            try:
                amount = Decimal(str(amount_raw))
                if amount <= 0:
                    amount = None
                    missing_fields.append("amount")
            except (InvalidOperation, ValueError):
                missing_fields.append("amount")
        else:
            missing_fields.append("amount")
        
        direction = result.get("direction", -1)
        if direction not in (1, -1):
            direction = -1
        
        event_type = result.get("event_type") or "其他"
        if event_type not in self.VALID_EVENT_TYPES:
            event_type = "其他"
        
        event_date_str = result.get("event_date")
        event_date = self._parse_date(event_date_str) if event_date_str else date.today()
        
        remark = result.get("remark")
        confidence = float(result.get("confidence", 0.5))
        
        # Adjust confidence based on missing fields
        if missing_fields:
            confidence = min(confidence, 0.5)
        
        # If required fields are missing, return failure
        if "contact_name" in missing_fields or "amount" in missing_fields:
            return ParseTextResponse(
                success=False,
                data=None,
                confidence=confidence,
                missing_fields=missing_fields,
            )
        
        # Create ParsedRecord
        parsed_record = ParsedRecord(
            contact_name=contact_name,
            direction=direction,
            amount=amount,
            event_type=event_type,
            event_date=event_date,
            remark=remark,
            confidence=confidence,
        )
        
        return ParseTextResponse(
            success=True,
            data=parsed_record,
            confidence=confidence,
            missing_fields=missing_fields,
        )
    
    async def _parse_with_rules(self, text: str) -> ParseTextResponse:
        """Parse text using rule-based extraction (fallback).
        
        This is used when LLM is not available or fails.
        
        Args:
            text: Natural language text to parse
            
        Returns:
            ParseTextResponse with parsed data
        """
        missing_fields = []
        
        # Extract amount
        amount = self._extract_amount(text)
        if amount is None:
            missing_fields.append("amount")
        
        # Extract name
        contact_name = self._extract_name(text)
        if not contact_name:
            missing_fields.append("contact_name")
        
        # Extract direction
        direction = self._extract_direction(text)
        
        # Extract event type
        event_type = self._extract_event_type(text)
        
        # Extract date
        event_date = self._extract_date(text)
        
        # Calculate confidence
        confidence = self._calculate_confidence(
            contact_name, amount, event_type, event_date
        )
        
        # If required fields are missing, return failure
        if "contact_name" in missing_fields or "amount" in missing_fields:
            return ParseTextResponse(
                success=False,
                data=None,
                confidence=confidence,
                missing_fields=missing_fields,
            )
        
        # Create ParsedRecord
        parsed_record = ParsedRecord(
            contact_name=contact_name,
            direction=direction,
            amount=amount,
            event_type=event_type,
            event_date=event_date,
            remark=None,
            confidence=confidence,
        )
        
        return ParseTextResponse(
            success=True,
            data=parsed_record,
            confidence=confidence,
            missing_fields=missing_fields,
        )
    
    def _extract_amount(self, text: str) -> Optional[Decimal]:
        """Extract amount from text.
        
        Args:
            text: Input text
            
        Returns:
            Extracted amount or None
        """
        # Pattern for amounts like "500元", "500块", "500", "五百"
        patterns = [
            r'(\d+(?:\.\d{1,2})?)\s*(?:元|块|块钱|人民币)',
            r'(?:随了?|送了?|给了?|收了?)\s*(\d+(?:\.\d{1,2})?)',
            r'(\d+(?:\.\d{1,2})?)\s*(?:的礼金|礼金)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    return Decimal(match.group(1))
                except InvalidOperation:
                    continue
        
        # Try to find any number
        numbers = re.findall(r'\d+(?:\.\d{1,2})?', text)
        for num in numbers:
            try:
                amount = Decimal(num)
                if 10 <= amount <= 100000:  # Reasonable gift amount range
                    return amount
            except InvalidOperation:
                continue
        
        return None
    
    def _extract_name(self, text: str) -> Optional[str]:
        """Extract contact name from text.
        
        Args:
            text: Input text
            
        Returns:
            Extracted name or None
        """
        # Common non-name words/prefixes to filter out
        non_name_words = [
            '今天', '昨天', '前天', '上周', '上个月', '去年', '今日', '昨日',
            '随了', '送了', '给了', '收了', '收到', '元', '块', '块钱',
        ]
        
        # Characters that should not start a name (date-related)
        # Note: '周' is NOT included because it's a common Chinese surname (Zhou)
        invalid_name_starts = ['日', '月', '年', '天']
        
        def is_valid_name(name: str) -> bool:
            """Check if extracted name is valid."""
            if not name or len(name) < 2:
                return False
            if name in non_name_words:
                return False
            if re.search(r'\d', name):
                return False
            # Name should not start with date-related characters
            if name[0] in invalid_name_starts:
                return False
            return True
        
        # Pattern for names like "给张三", "张三结婚"
        # Use non-greedy matching and explicit 2-3 character names (most Chinese names)
        patterns = [
            # "给张三结婚" - name before event (2-3 chars, non-greedy)
            r'(?:给|送|随)\s*([\u4e00-\u9fff]{2,3}?)(?:结婚|满月|生日|乔迁|丧事|升学|开业|寿宴)',
            # "收到张三的" - name after income keyword
            r'(?:收到|收了)\s*([\u4e00-\u9fff]{2,3}?)(?:的|送的|给的)',
            # "收到张三结婚" - name after income keyword before event
            r'(?:收到|收了)\s*([\u4e00-\u9fff]{2,3}?)(?:结婚|满月|生日|乔迁|丧事|升学|开业|寿宴)',
            # "给张三随" - name after action verb
            r'(?:给|送)\s*([\u4e00-\u9fff]{2,3}?)(?:随|送)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                name = match.group(1).strip()
                if is_valid_name(name):
                    return name
        
        # Fallback: try to find name directly before event (without action verb)
        # This handles cases like "今天张三结婚" or "1月15日张三结婚"
        # Look for name pattern that's NOT preceded by date characters
        event_pattern = r'(?:[\d年月日号天周]+)?\s*([\u4e00-\u9fff]{2,3})(?:结婚|满月|生日|乔迁|丧事|升学|开业|寿宴)'
        match = re.search(event_pattern, text)
        if match:
            name = match.group(1).strip()
            # Additional check: name should not start with action verbs
            action_verbs = ['给', '送', '随', '收']
            if is_valid_name(name) and name[0] not in action_verbs:
                return name
        
        return None
    
    def _extract_direction(self, text: str) -> int:
        """Extract transaction direction from text.
        
        Args:
            text: Input text
            
        Returns:
            1 for income, -1 for expense
        """
        income_keywords = ['收到', '收了', '给我', '送我', '收入']
        expense_keywords = ['给', '送', '随', '随礼', '随了', '支出']
        
        text_lower = text.lower()
        
        for keyword in income_keywords:
            if keyword in text_lower:
                return 1
        
        # Default to expense
        return -1
    
    def _extract_event_type(self, text: str) -> str:
        """Extract event type from text.
        
        Args:
            text: Input text
            
        Returns:
            Event type string
        """
        event_keywords = {
            '结婚': ['结婚', '婚礼', '婚宴', '喜酒'],
            '满月': ['满月', '满月酒', '百日', '周岁'],
            '生日': ['生日', '寿辰', '过生日'],
            '乔迁': ['乔迁', '搬家', '新居', '入宅'],
            '丧事': ['丧事', '白事', '葬礼', '追悼'],
            '升学': ['升学', '考上', '录取', '入学'],
            '开业': ['开业', '开张', '开店'],
            '寿宴': ['寿宴', '大寿', '寿酒'],
        }
        
        for event_type, keywords in event_keywords.items():
            for keyword in keywords:
                if keyword in text:
                    return event_type
        
        return '其他'
    
    def _extract_date(self, text: str) -> date:
        """Extract date from text.
        
        Args:
            text: Input text
            
        Returns:
            Extracted date or today's date
        """
        today = date.today()
        
        # Relative date patterns
        relative_dates = {
            '今天': today,
            '今日': today,
            '昨天': today - timedelta(days=1),
            '昨日': today - timedelta(days=1),
            '前天': today - timedelta(days=2),
            '上周': today - timedelta(days=7),
            '上星期': today - timedelta(days=7),
            '上个月': today - timedelta(days=30),
            '去年': today - timedelta(days=365),
        }
        
        for keyword, date_value in relative_dates.items():
            if keyword in text:
                return date_value
        
        # Try to parse specific dates
        # Pattern: YYYY年MM月DD日 or MM月DD日 or MM-DD or YYYY-MM-DD
        patterns = [
            (r'(\d{4})年(\d{1,2})月(\d{1,2})日?', lambda m: date(int(m.group(1)), int(m.group(2)), int(m.group(3)))),
            (r'(\d{1,2})月(\d{1,2})日?', lambda m: date(today.year, int(m.group(1)), int(m.group(2)))),
            (r'(\d{4})-(\d{1,2})-(\d{1,2})', lambda m: date(int(m.group(1)), int(m.group(2)), int(m.group(3)))),
            (r'(\d{1,2})-(\d{1,2})', lambda m: date(today.year, int(m.group(1)), int(m.group(2)))),
        ]
        
        for pattern, date_func in patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    return date_func(match)
                except ValueError:
                    continue
        
        return today
    
    def _parse_date(self, date_str: str) -> date:
        """Parse date string to date object.
        
        Args:
            date_str: Date string in various formats
            
        Returns:
            Parsed date or today's date
        """
        if not date_str:
            return date.today()
        
        # Try ISO format first
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            pass
        
        # Try other formats
        formats = ["%Y年%m月%d日", "%m月%d日", "%Y/%m/%d", "%m/%d"]
        for fmt in formats:
            try:
                parsed = datetime.strptime(date_str, fmt)
                if fmt in ["%m月%d日", "%m/%d"]:
                    return date(date.today().year, parsed.month, parsed.day)
                return parsed.date()
            except ValueError:
                continue
        
        return date.today()
    
    def _calculate_confidence(
        self,
        contact_name: Optional[str],
        amount: Optional[Decimal],
        event_type: str,
        event_date: date,
    ) -> float:
        """Calculate confidence score based on extracted fields.
        
        Args:
            contact_name: Extracted name
            amount: Extracted amount
            event_type: Extracted event type
            event_date: Extracted date
            
        Returns:
            Confidence score between 0 and 1
        """
        score = 0.0
        
        if contact_name:
            score += 0.3
        if amount:
            score += 0.3
        if event_type != '其他':
            score += 0.2
        if event_date != date.today():
            score += 0.2
        else:
            score += 0.1  # Partial credit for default date
        
        return min(score, 1.0)
    
    def get_missing_fields(self, parsed_data: Optional[Dict[str, Any]]) -> List[str]:
        """Get list of missing required fields.
        
        Args:
            parsed_data: Parsed data dict
            
        Returns:
            List of missing field names
        """
        if not parsed_data:
            return self.REQUIRED_FIELDS.copy()
        
        missing = []
        for field in self.REQUIRED_FIELDS:
            if not parsed_data.get(field):
                missing.append(field)
        
        return missing
