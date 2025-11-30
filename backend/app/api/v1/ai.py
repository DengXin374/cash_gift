"""AI API routes for natural language parsing and intelligent queries.

Implements endpoints for:
- Natural language text parsing to structured gift records
- Intelligent query processing with natural language responses

Requirements: 2.1, 6.1
"""
from typing import Optional, List, Dict, Any

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field

from app.core.deps import CurrentUser, DbSession
from app.schemas.ledger import ParseTextRequest, ParseTextResponse
from app.services.ai.parser_service import ParserService
from app.services.ai.query_service import QueryService, QueryIntent


router = APIRouter(prefix="/ai", tags=["ai"])


# Request/Response schemas for query endpoint
class ChatQueryRequest(BaseModel):
    """Request schema for chat query."""
    question: str = Field(..., min_length=1, max_length=500, description="Natural language question")


class ChatQueryResponse(BaseModel):
    """Response schema for chat query."""
    success: bool
    intent: str
    answer: str
    data: Dict[str, Any] = Field(default_factory=dict)
    records: List[Dict[str, Any]] = Field(default_factory=list)
    confidence: float = 0.0
    has_more: bool = False


@router.post("/parse-text", response_model=ParseTextResponse)
async def parse_text(
    request: ParseTextRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ParseTextResponse:
    """Parse natural language text into a structured gift record.
    
    This endpoint uses AI to extract structured data from natural language
    descriptions of gift transactions. The extracted data includes:
    - contact_name: Name of the person involved
    - direction: 1 for income (receiving), -1 for expense (giving)
    - amount: Gift amount
    - event_type: Type of event (wedding, birthday, etc.)
    - event_date: Date of the event
    - remark: Optional notes
    
    The response includes a confidence score indicating how certain the
    AI is about the extraction. If required fields (name, amount) cannot
    be extracted, the response will indicate which fields are missing.
    
    Args:
        request: Parse text request containing the natural language input
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ParseTextResponse with parsed data, confidence, and missing fields
        
    Example:
        Input: "昨天给张三结婚随了500元"
        Output: {
            "success": true,
            "data": {
                "contact_name": "张三",
                "direction": -1,
                "amount": 500.00,
                "event_type": "结婚",
                "event_date": "2025-11-28",
                "remark": null,
                "confidence": 0.95
            },
            "confidence": 0.95,
            "missing_fields": []
        }
    """
    parser_service = ParserService()
    result = await parser_service.parse_text(request.text)
    return result


@router.post("/query", response_model=ChatQueryResponse)
async def chat_query(
    request: ChatQueryRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ChatQueryResponse:
    """Process a natural language query about gift records.
    
    This endpoint understands various types of queries:
    - Total statistics: "我一共收了多少礼金"
    - Contact-specific: "我和张三的人情账"
    - Time period: "去年随出去多少"
    - Event type: "结婚随了多少礼"
    - Balance check: "我现在是收多还是送多"
    
    The response includes:
    - A natural language answer
    - Structured data (totals, statistics)
    - Matching records (if applicable)
    
    Args:
        request: Query request containing the natural language question
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ChatQueryResponse with answer, data, and matching records
        
    Example:
        Input: "我和张三的人情账"
        Output: {
            "success": true,
            "intent": "contact_stats",
            "answer": "您与张三一共有3笔往来，目前您净支出200元。",
            "data": {
                "contact_name": "张三",
                "total_income": 300,
                "total_expense": 500,
                "net_balance": -200,
                "record_count": 3
            },
            "records": [...],
            "confidence": 0.85,
            "has_more": false
        }
    """
    query_service = QueryService()
    
    # Parse the query to get intent and parameters
    intent, params, confidence = await query_service.parse_query(request.question)
    
    if intent == QueryIntent.UNKNOWN:
        return ChatQueryResponse(
            success=False,
            intent=intent.value,
            answer="抱歉，我没有理解您的问题。您可以问我关于礼金收支、特定联系人往来、或者某个时间段的统计。",
            data={},
            records=[],
            confidence=confidence,
            has_more=False,
        )
    
    # Import here to avoid circular imports
    from app.services.ledger_service import LedgerService
    from app.services.contact_service import ContactService
    
    ledger_service = LedgerService(db)
    contact_service = ContactService(db)
    
    # Execute query based on intent
    data: Dict[str, Any] = {}
    records: List[Dict[str, Any]] = []
    
    try:
        if intent == QueryIntent.CONTACT_STATS:
            # Query for specific contact
            contact_name = params.get("contact_name")
            if contact_name:
                data["contact_name"] = contact_name
                # Get records for this contact
                result = await ledger_service.list_records(
                    user_id=current_user.id,
                    contact_name=contact_name,
                    page_size=100,
                )
                data["record_count"] = result.total
                data["total_income"] = sum(
                    float(r.amount) for r in result.items if r.direction == 1
                )
                data["total_expense"] = sum(
                    float(r.amount) for r in result.items if r.direction == -1
                )
                data["net_balance"] = data["total_income"] - data["total_expense"]
                records = [
                    {
                        "id": r.id,
                        "contact_name": r.contact_name,
                        "direction": r.direction,
                        "amount": float(r.amount),
                        "event_type": r.event_type,
                        "event_date": r.event_date.isoformat(),
                    }
                    for r in result.items[:10]
                ]
        
        elif intent == QueryIntent.PERIOD_STATS:
            # Query for time period
            start_date = params.get("start_date")
            end_date = params.get("end_date")
            year = params.get("year")
            
            if year:
                data["period"] = f"{year}年"
            elif start_date and end_date:
                data["period"] = f"{start_date}至{end_date}"
            
            from datetime import date as date_type
            start = date_type.fromisoformat(start_date) if start_date else None
            end = date_type.fromisoformat(end_date) if end_date else None
            
            result = await ledger_service.list_records(
                user_id=current_user.id,
                start_date=start,
                end_date=end,
                page_size=100,
            )
            data["record_count"] = result.total
            data["total_income"] = sum(
                float(r.amount) for r in result.items if r.direction == 1
            )
            data["total_expense"] = sum(
                float(r.amount) for r in result.items if r.direction == -1
            )
            data["net_balance"] = data["total_income"] - data["total_expense"]
        
        elif intent == QueryIntent.TOTAL_STATS or intent == QueryIntent.BALANCE_CHECK:
            # Query for total stats
            result = await ledger_service.list_records(
                user_id=current_user.id,
                page_size=1000,
            )
            data["record_count"] = result.total
            data["total_income"] = sum(
                float(r.amount) for r in result.items if r.direction == 1
            )
            data["total_expense"] = sum(
                float(r.amount) for r in result.items if r.direction == -1
            )
            data["net_balance"] = data["total_income"] - data["total_expense"]
        
        elif intent == QueryIntent.EVENT_STATS:
            # Query for event type
            event_type = params.get("event_type")
            if event_type:
                data["event_type"] = event_type
                result = await ledger_service.list_records(
                    user_id=current_user.id,
                    event_type=event_type,
                    page_size=100,
                )
                data["record_count"] = result.total
                data["total_income"] = sum(
                    float(r.amount) for r in result.items if r.direction == 1
                )
                data["total_expense"] = sum(
                    float(r.amount) for r in result.items if r.direction == -1
                )
                data["net_balance"] = data["total_income"] - data["total_expense"]
        
        elif intent == QueryIntent.SEARCH_RECORDS:
            # Search records
            result = await ledger_service.list_records(
                user_id=current_user.id,
                contact_name=params.get("contact_name"),
                event_type=params.get("event_type"),
                page_size=20,
            )
            data["record_count"] = result.total
            records = [
                {
                    "id": r.id,
                    "contact_name": r.contact_name,
                    "direction": r.direction,
                    "amount": float(r.amount),
                    "event_type": r.event_type,
                    "event_date": r.event_date.isoformat(),
                }
                for r in result.items
            ]
        
        # Generate natural language response
        answer = await query_service.generate_response(
            question=request.question,
            intent=intent,
            data=data,
        )
        
        return ChatQueryResponse(
            success=True,
            intent=intent.value,
            answer=answer,
            data=data,
            records=records,
            confidence=confidence,
            has_more=len(records) < data.get("record_count", 0),
        )
        
    except Exception as e:
        return ChatQueryResponse(
            success=False,
            intent=intent.value,
            answer=f"查询时出现错误，请稍后再试。",
            data={},
            records=[],
            confidence=0.0,
            has_more=False,
        )
