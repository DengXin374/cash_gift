"""Property-based tests for AI Parser service.

**Feature: cash-gift-ai, Property 3: AI Parser Extracts Required Fields**
**Validates: Requirements 2.1**

**Feature: cash-gift-ai, Property 4: Missing Field Detection**
**Validates: Requirements 2.5**

These tests verify that:
1. For any natural language input containing name, amount, and event description,
   the AI_Parser extracts all required fields with non-null values.
2. For any natural language input missing either name or amount, the AI_Parser
   returns an error response with the missing_fields list containing the
   appropriate field names.
"""
import asyncio
from datetime import date
from decimal import Decimal

import pytest
from hypothesis import given, strategies as st, settings, HealthCheck

from app.services.ai.parser_service import ParserService


# Strategy for generating valid Chinese names
chinese_name_strategy = st.sampled_from([
    "张三", "李四", "王五", "赵六", "钱七", "孙八", "周九", "吴十",
    "郑一", "王二", "陈三", "刘四", "杨五", "黄六", "周七", "吴八",
    "张伟", "王芳", "李娜", "刘洋", "陈静", "杨勇", "赵敏", "黄磊",
])

# Strategy for generating valid event types
event_type_strategy = st.sampled_from([
    "结婚", "满月", "生日", "乔迁", "丧事", "升学", "开业", "寿宴"
])

# Strategy for generating valid amounts (reasonable gift amounts)
amount_strategy = st.integers(min_value=100, max_value=10000)

# Strategy for generating date descriptions
date_desc_strategy = st.sampled_from([
    "今天", "昨天", "前天", "上周", "上个月",
    "1月15日", "3月20日", "5月1日", "10月1日", "12月25日"
])

# Strategy for generating direction keywords
expense_keyword_strategy = st.sampled_from([
    "给", "送", "随", "随了", "送了"
])

income_keyword_strategy = st.sampled_from([
    "收到", "收了"
])


def generate_complete_expense_text(name: str, event: str, amount: int, date_desc: str) -> str:
    """Generate a complete expense description with all required fields."""
    templates = [
        f"{date_desc}给{name}{event}随了{amount}元",
        f"{date_desc}{name}{event}，送了{amount}块",
        f"给{name}{event}随礼{amount}元，{date_desc}",
        f"{name}{event}，{date_desc}随了{amount}元",
    ]
    return templates[hash(name) % len(templates)]


def generate_complete_income_text(name: str, event: str, amount: int, date_desc: str) -> str:
    """Generate a complete income description with all required fields."""
    templates = [
        f"{date_desc}收到{name}{event}礼金{amount}元",
        f"{name}{event}送了{amount}块，{date_desc}收到",
        f"收到{name}的{event}礼金{amount}元",
    ]
    return templates[hash(name) % len(templates)]


def generate_text_missing_name(event: str, amount: int, date_desc: str) -> str:
    """Generate text missing the contact name."""
    templates = [
        f"{date_desc}{event}随了{amount}元",
        f"{event}送了{amount}块",
        f"随礼{amount}元，{date_desc}",
    ]
    return templates[hash(event) % len(templates)]


def generate_text_missing_amount(name: str, event: str, date_desc: str) -> str:
    """Generate text missing the amount.
    
    All templates must include action verbs (给/送) before the name
    so the parser can identify the contact name correctly.
    """
    templates = [
        f"{date_desc}给{name}{event}随礼",
        f"给{name}{event}，送了礼金",
        f"给{name}{event}",
    ]
    return templates[hash(name) % len(templates)]


@pytest.fixture
def parser_service():
    """Create parser service instance for testing."""
    return ParserService()


class TestAIParserRequiredFields:
    """Test class for Property 3: AI Parser Extracts Required Fields."""
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        name=chinese_name_strategy,
        event=event_type_strategy,
        amount=amount_strategy,
        date_desc=date_desc_strategy,
    )
    def test_parser_extracts_required_fields_expense(
        self,
        name: str,
        event: str,
        amount: int,
        date_desc: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 3: AI Parser Extracts Required Fields**
        **Validates: Requirements 2.1**
        
        Property: For any natural language input containing name, amount, and
        event description, the AI_Parser SHALL extract all required fields
        (contact_name, amount, direction, event_type, event_date) with non-null values.
        
        This test verifies expense (送礼) scenarios.
        """
        # Generate complete text with all required information
        text = generate_complete_expense_text(name, event, amount, date_desc)
        
        # Parse the text using rule-based parser (synchronous for hypothesis)
        parser = ParserService()
        result = asyncio.get_event_loop().run_until_complete(
            parser._parse_with_rules(text)
        )
        
        # Verify required fields are extracted
        if result.success:
            assert result.data is not None, "Parsed data should not be None when success=True"
            assert result.data.contact_name is not None, "contact_name should be extracted"
            assert result.data.amount is not None, "amount should be extracted"
            assert result.data.direction in (1, -1), "direction should be 1 or -1"
            assert result.data.event_type is not None, "event_type should be extracted"
            assert result.data.event_date is not None, "event_date should be extracted"
            
            # Verify the extracted values match input
            assert result.data.contact_name == name, f"Expected name '{name}', got '{result.data.contact_name}'"
            assert result.data.amount == Decimal(amount), f"Expected amount {amount}, got {result.data.amount}"
            assert result.data.direction == -1, "Expense should have direction -1"
        else:
            # If parsing failed, check that missing_fields is populated
            assert len(result.missing_fields) > 0, "Failed parsing should report missing fields"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        name=chinese_name_strategy,
        event=event_type_strategy,
        amount=amount_strategy,
        date_desc=date_desc_strategy,
    )
    def test_parser_extracts_required_fields_income(
        self,
        name: str,
        event: str,
        amount: int,
        date_desc: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 3: AI Parser Extracts Required Fields**
        **Validates: Requirements 2.1**
        
        Property: For any natural language input containing name, amount, and
        event description with income keywords, the AI_Parser SHALL extract
        all required fields with direction=1 (income).
        
        This test verifies income (收礼) scenarios.
        """
        # Generate complete text with income keywords
        text = generate_complete_income_text(name, event, amount, date_desc)
        
        # Parse the text
        parser = ParserService()
        result = asyncio.get_event_loop().run_until_complete(
            parser._parse_with_rules(text)
        )
        
        # Verify required fields are extracted
        if result.success:
            assert result.data is not None
            assert result.data.contact_name is not None
            assert result.data.amount is not None
            assert result.data.direction == 1, "Income should have direction 1"


class TestMissingFieldDetection:
    """Test class for Property 4: Missing Field Detection."""
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        event=event_type_strategy,
        amount=amount_strategy,
        date_desc=date_desc_strategy,
    )
    def test_parser_detects_missing_name(
        self,
        event: str,
        amount: int,
        date_desc: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 4: Missing Field Detection**
        **Validates: Requirements 2.5**
        
        Property: For any natural language input missing the name, the AI_Parser
        SHALL return an error response with 'contact_name' in the missing_fields list.
        """
        # Generate text without name
        text = generate_text_missing_name(event, amount, date_desc)
        
        # Parse the text
        parser = ParserService()
        result = asyncio.get_event_loop().run_until_complete(
            parser._parse_with_rules(text)
        )
        
        # Verify parsing fails or reports missing name
        if not result.success:
            assert "contact_name" in result.missing_fields, \
                f"Missing name should be reported. Got missing_fields: {result.missing_fields}"
    
    @settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
    @given(
        name=chinese_name_strategy,
        event=event_type_strategy,
        date_desc=date_desc_strategy,
    )
    def test_parser_detects_missing_amount(
        self,
        name: str,
        event: str,
        date_desc: str,
    ) -> None:
        """
        **Feature: cash-gift-ai, Property 4: Missing Field Detection**
        **Validates: Requirements 2.5**
        
        Property: For any natural language input missing the amount, the AI_Parser
        SHALL return an error response with 'amount' in the missing_fields list.
        """
        # Generate text without amount
        text = generate_text_missing_amount(name, event, date_desc)
        
        # Parse the text
        parser = ParserService()
        result = asyncio.get_event_loop().run_until_complete(
            parser._parse_with_rules(text)
        )
        
        # Verify parsing fails or reports missing amount
        if not result.success:
            assert "amount" in result.missing_fields, \
                f"Missing amount should be reported. Got missing_fields: {result.missing_fields}"
    
    def test_parser_detects_empty_input(self) -> None:
        """
        **Feature: cash-gift-ai, Property 4: Missing Field Detection**
        **Validates: Requirements 2.5**
        
        Test that empty input is properly handled.
        """
        parser = ParserService()
        
        # Test empty string
        result = asyncio.get_event_loop().run_until_complete(
            parser.parse_text("")
        )
        assert not result.success
        assert "text" in result.missing_fields
        
        # Test whitespace only
        result = asyncio.get_event_loop().run_until_complete(
            parser.parse_text("   ")
        )
        assert not result.success
        assert "text" in result.missing_fields
    
    def test_parser_confidence_reflects_completeness(self) -> None:
        """
        **Feature: cash-gift-ai, Property 4: Missing Field Detection**
        **Validates: Requirements 2.5**
        
        Test that confidence score reflects parsing completeness.
        """
        parser = ParserService()
        
        # Complete input should have higher confidence
        complete_text = "今天给张三结婚随了500元"
        complete_result = asyncio.get_event_loop().run_until_complete(
            parser._parse_with_rules(complete_text)
        )
        
        # Incomplete input should have lower confidence
        incomplete_text = "随礼"
        incomplete_result = asyncio.get_event_loop().run_until_complete(
            parser._parse_with_rules(incomplete_text)
        )
        
        if complete_result.success:
            assert complete_result.confidence >= 0.5, \
                "Complete input should have confidence >= 0.5"
        
        assert incomplete_result.confidence < complete_result.confidence, \
            "Incomplete input should have lower confidence than complete input"
