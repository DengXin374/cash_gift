"""Property-based tests for JSON serialization round-trip.

**Feature: cash-gift-ai, Property 2: Natural Language Parsing Round-Trip**
**Validates: Requirements 2.6, 2.7**

This test verifies that for any valid ParsedRecord object, serializing to JSON
and deserializing back produces an equivalent ParsedRecord object with identical
field values.
"""
from datetime import date
from decimal import Decimal

from hypothesis import given, strategies as st, settings, HealthCheck

from app.schemas.ledger import ParsedRecord


# Strategy for generating valid names (using common Chinese names and ASCII)
name_strategy = st.sampled_from([
    "张三", "李四", "王五", "赵六", "钱七", "孙八", "周九", "吴十",
    "郑一", "王二", "陈三", "刘四", "杨五", "黄六", "周七", "吴八",
    "John", "Jane", "Bob", "Alice", "Tom", "Mary", "David", "Sarah"
]) | st.text(
    alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ",
    min_size=1,
    max_size=10,
)

# Strategy for generating valid event types
event_type_strategy = st.sampled_from(["结婚", "满月", "生日", "乔迁", "丧事", "其他"])

# Strategy for generating valid amounts (positive decimals with 2 decimal places)
amount_strategy = st.decimals(
    min_value=Decimal("0.01"),
    max_value=Decimal("999999.99"),
    places=2,
    allow_nan=False,
    allow_infinity=False,
)

# Strategy for generating valid dates
date_strategy = st.dates(
    min_value=date(2000, 1, 1),
    max_value=date(2030, 12, 31),
)

# Strategy for generating optional remarks
remark_strategy = st.none() | st.text(max_size=100).filter(
    lambda x: x is None or len(x) <= 255
)

# Strategy for generating confidence scores
confidence_strategy = st.floats(
    min_value=0.0,
    max_value=1.0,
    allow_nan=False,
    allow_infinity=False,
)


@settings(max_examples=100, suppress_health_check=[HealthCheck.too_slow])
@given(
    contact_name=name_strategy,
    direction=st.sampled_from([1, -1]),
    amount=amount_strategy,
    event_type=event_type_strategy,
    event_date=date_strategy,
    remark=remark_strategy,
    confidence=confidence_strategy,
)
def test_parsed_record_json_roundtrip(
    contact_name: str,
    direction: int,
    amount: Decimal,
    event_type: str,
    event_date: date,
    remark: str | None,
    confidence: float,
) -> None:
    """
    **Feature: cash-gift-ai, Property 2: Natural Language Parsing Round-Trip**
    **Validates: Requirements 2.6, 2.7**
    
    Property: For any valid ParsedRecord object, serializing to JSON and
    deserializing back SHALL produce an equivalent ParsedRecord object
    with identical field values.
    
    This tests the round-trip property of JSON serialization/deserialization
    for the ParsedRecord schema, ensuring data integrity during transmission
    and storage.
    """
    # Create the original record
    original = ParsedRecord(
        contact_name=contact_name,
        direction=direction,
        amount=amount,
        event_type=event_type,
        event_date=event_date,
        remark=remark,
        confidence=confidence,
    )
    
    # Serialize to JSON string
    json_str = original.model_dump_json()
    
    # Deserialize back to ParsedRecord
    restored = ParsedRecord.model_validate_json(json_str)
    
    # Verify all fields are identical
    assert restored.contact_name == original.contact_name
    assert restored.direction == original.direction
    assert restored.amount == original.amount
    assert restored.event_type == original.event_type
    assert restored.event_date == original.event_date
    assert restored.remark == original.remark
    assert abs(restored.confidence - original.confidence) < 1e-9  # Float comparison
    
    # Also verify the objects are equal
    assert restored == original
