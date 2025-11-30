"""Import/Export API routes for Excel data operations.

Implements endpoints for:
- Excel file import with preview and validation
- Excel file export with download link management

Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 9.1, 9.2
"""
from datetime import datetime
from decimal import Decimal
from typing import Optional, List, Dict, Any

from fastapi import APIRouter, HTTPException, status, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
import io

from app.core.deps import CurrentUser, DbSession
from app.models.import_batch import ImportBatch
from app.services.import_service import (
    ImportService,
    ParseResult,
    RowValidationResult,
    InvalidFileFormatError,
    InvalidHeadersError,
)
from app.services.export_service import ExportService


router = APIRouter(prefix="/import-export", tags=["import-export"])


# ============== Request/Response Schemas ==============

class ExcelRowPreview(BaseModel):
    """Schema for a single row in Excel preview."""
    row_number: int
    is_valid: bool
    contact_name: Optional[str] = None
    amount: Optional[str] = None  # String to preserve decimal precision
    direction: Optional[int] = None
    event_type: Optional[str] = None
    event_date: Optional[str] = None
    remark: Optional[str] = None
    errors: List[str] = Field(default_factory=list)


class ExcelParseResponse(BaseModel):
    """Response schema for Excel parsing/preview."""
    success: bool
    batch_id: int
    total_rows: int
    valid_rows: int
    invalid_rows: int
    rows: List[ExcelRowPreview]
    errors: List[str] = Field(default_factory=list)
    message: str = ""


class ExcelConfirmRequest(BaseModel):
    """Request schema for confirming Excel import."""
    batch_id: int = Field(..., description="Import batch ID")
    selected_rows: List[int] = Field(..., description="Row numbers to import (1-indexed)")


class ExcelConfirmResponse(BaseModel):
    """Response schema for Excel import confirmation."""
    success: bool
    batch_id: int
    total_count: int
    success_count: int
    failed_count: int
    errors: List[str] = Field(default_factory=list)
    message: str


class ExportRequest(BaseModel):
    """Request schema for data export."""
    start_date: Optional[datetime] = Field(None, description="Start date filter")
    end_date: Optional[datetime] = Field(None, description="End date filter")


class ExportResponse(BaseModel):
    """Response schema for export request."""
    success: bool
    download_url: str = ""
    filename: str = ""
    record_count: int = 0
    expires_at: Optional[datetime] = None
    message: str = ""


class BatchStatusResponse(BaseModel):
    """Response schema for batch status."""
    id: int
    type: str
    status: str
    total_count: int
    success_count: int
    failed_count: int
    created_at: datetime
    updated_at: datetime


# ============== In-memory storage for parsed data ==============
# In production, use Redis or database to store parsed data
_parsed_data_cache: Dict[int, List[RowValidationResult]] = {}


# ============== Excel Import Endpoints ==============

@router.post("/excel/parse", response_model=ExcelParseResponse)
async def parse_excel_file(
    current_user: CurrentUser,
    db: DbSession,
    file: UploadFile = File(..., description="Excel file to parse"),
) -> ExcelParseResponse:
    """Parse and validate Excel file for import preview.
    
    This endpoint:
    1. Accepts an uploaded Excel file
    2. Validates column headers against expected format
    3. Parses and validates each row
    4. Creates an import batch for tracking
    5. Returns parsed rows for user review
    
    The user can then select rows and confirm import.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        file: Uploaded Excel file (.xlsx)
        
    Returns:
        ExcelParseResponse with parsed rows and validation status
        
    Raises:
        400: If file format is invalid or headers don't match
    """
    # Validate file type
    if not file.filename or not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="请上传Excel文件（.xlsx或.xls格式）",
        )
    
    # Read file content
    try:
        file_data = await file.read()
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"无法读取文件: {str(e)}",
        )
    
    # Initialize import service
    import_service = ImportService(db)
    
    # Create import batch
    batch = await import_service.create_import_batch(user_id=current_user.id)
    
    try:
        # Parse Excel file
        parse_result = import_service.parse_excel(file_data)
        
        # Store parsed data in cache for later confirmation
        _parsed_data_cache[batch.id] = parse_result.rows
        
        # Update batch with parse results
        batch.total_count = parse_result.total_rows
        batch.success_count = parse_result.valid_rows
        batch.failed_count = parse_result.invalid_rows
        batch.status = "processing"
        await db.commit()
        
        # Convert to response format
        row_previews = [
            ExcelRowPreview(
                row_number=row.row_number,
                is_valid=row.is_valid,
                contact_name=row.contact_name,
                amount=str(row.amount) if row.amount else None,
                direction=row.direction,
                event_type=row.event_type,
                event_date=row.event_date.isoformat() if row.event_date else None,
                remark=row.remark,
                errors=row.errors,
            )
            for row in parse_result.rows
        ]
        
        return ExcelParseResponse(
            success=parse_result.success,
            batch_id=batch.id,
            total_rows=parse_result.total_rows,
            valid_rows=parse_result.valid_rows,
            invalid_rows=parse_result.invalid_rows,
            rows=row_previews,
            errors=parse_result.errors,
            message="解析成功" if parse_result.success else (
                f"共{parse_result.total_rows}行，{parse_result.invalid_rows}行有错误"
            ),
        )
        
    except InvalidFileFormatError as e:
        batch.status = "failed"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except InvalidHeadersError as e:
        batch.status = "failed"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        batch.status = "failed"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"解析过程中发生错误: {str(e)}",
        )


@router.post("/excel/confirm", response_model=ExcelConfirmResponse)
async def confirm_excel_import(
    request: ExcelConfirmRequest,
    current_user: CurrentUser,
    db: DbSession,
) -> ExcelConfirmResponse:
    """Confirm and import selected rows from parsed Excel file.
    
    This endpoint:
    1. Validates the batch belongs to the current user
    2. Filters rows by selected row numbers
    3. Creates ledger records for valid selected rows
    4. Updates the batch status
    
    Args:
        request: Confirmation request with batch ID and selected rows
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        ExcelConfirmResponse with import results
        
    Raises:
        404: If batch not found
        403: If batch doesn't belong to user
        400: If batch is not in valid state or no parsed data found
    """
    from sqlalchemy import select
    
    # Get the import batch
    result = await db.execute(
        select(ImportBatch).where(ImportBatch.id == request.batch_id)
    )
    batch = result.scalar_one_or_none()
    
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="导入批次不存在",
        )
    
    # Verify ownership
    if batch.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此导入批次",
        )
    
    # Check batch status
    if batch.status not in ("pending", "processing"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"批次状态为'{batch.status}'，无法确认导入",
        )
    
    # Get parsed data from cache
    parsed_rows = _parsed_data_cache.get(batch.id)
    if not parsed_rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="解析数据已过期，请重新上传文件",
        )
    
    # Filter selected rows
    selected_row_numbers = set(request.selected_rows)
    selected_rows = [
        row for row in parsed_rows
        if row.row_number in selected_row_numbers
    ]
    
    if not selected_rows:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="未选择任何行",
        )
    
    # Import records
    import_service = ImportService(db)
    import_result = await import_service.import_records(
        user_id=current_user.id,
        batch_id=batch.id,
        rows=selected_rows,
    )
    
    # Clean up cache
    if batch.id in _parsed_data_cache:
        del _parsed_data_cache[batch.id]
    
    await db.commit()
    
    return ExcelConfirmResponse(
        success=import_result.success,
        batch_id=batch.id,
        total_count=import_result.total_count,
        success_count=import_result.success_count,
        failed_count=import_result.failed_count,
        errors=import_result.errors,
        message=f"成功导入 {import_result.success_count} 条记录" + (
            f"，{import_result.failed_count} 条失败" if import_result.failed_count > 0 else ""
        ),
    )


@router.get("/excel/template")
async def download_excel_template(
    current_user: CurrentUser,
    db: DbSession,
) -> StreamingResponse:
    """Download Excel import template.
    
    Returns an Excel file with correct column headers and an example row.
    
    Args:
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Excel file as streaming response
    """
    import_service = ImportService(db)
    template_data = import_service.generate_template()
    
    return StreamingResponse(
        io.BytesIO(template_data),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=礼金记录导入模板.xlsx"
        },
    )


# ============== Excel Export Endpoints ==============

@router.post("/export", response_model=ExportResponse)
async def export_records(
    current_user: CurrentUser,
    db: DbSession,
    start_date: Optional[datetime] = Query(None, description="Start date filter"),
    end_date: Optional[datetime] = Query(None, description="End date filter"),
) -> ExportResponse:
    """Export user's ledger records to Excel file.
    
    This endpoint:
    1. Queries all user's records (with optional date filters)
    2. Generates an Excel file
    3. Returns a download URL valid for 24 hours
    
    Args:
        current_user: Current authenticated user
        db: Database session
        start_date: Optional start date filter
        end_date: Optional end date filter
        
    Returns:
        ExportResponse with download URL
    """
    export_service = ExportService(db)
    
    # Generate export
    export_result = await export_service.export_records_to_excel(
        user_id=current_user.id,
        start_date=start_date,
        end_date=end_date,
    )
    
    if not export_result.success:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=export_result.error or "导出失败",
        )
    
    # Store export for download
    export_id = export_service.generate_export_id(current_user.id)
    export_service.store_export(
        export_id=export_id,
        file_data=export_result.file_data,
        filename=export_result.filename,
    )
    
    # Get expiration time
    from datetime import timedelta
    expires_at = datetime.now() + timedelta(hours=24)
    
    return ExportResponse(
        success=True,
        download_url=f"/api/v1/import-export/download/{export_id}",
        filename=export_result.filename,
        record_count=export_result.record_count,
        expires_at=expires_at,
        message=f"导出成功，共 {export_result.record_count} 条记录",
    )


@router.get("/download/{export_id}")
async def download_export(
    export_id: str,
    current_user: CurrentUser,
    db: DbSession,
) -> StreamingResponse:
    """Download exported Excel file.
    
    Args:
        export_id: Export identifier
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Excel file as streaming response
        
    Raises:
        404: If export not found or expired
    """
    export_service = ExportService(db)
    export_data = export_service.get_export(export_id)
    
    if not export_data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="下载链接已过期或不存在",
        )
    
    return StreamingResponse(
        io.BytesIO(export_data["file_data"]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename={export_data['filename']}"
        },
    )


# ============== Batch Status Endpoints ==============

@router.get("/batch/{batch_id}", response_model=BatchStatusResponse)
async def get_batch_status(
    batch_id: int,
    current_user: CurrentUser,
    db: DbSession,
) -> BatchStatusResponse:
    """Get import batch status.
    
    Args:
        batch_id: Import batch ID
        current_user: Current authenticated user
        db: Database session
        
    Returns:
        Batch status information
        
    Raises:
        404: If batch not found
        403: If batch doesn't belong to user
    """
    from sqlalchemy import select
    
    result = await db.execute(
        select(ImportBatch).where(ImportBatch.id == batch_id)
    )
    batch = result.scalar_one_or_none()
    
    if not batch:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="导入批次不存在",
        )
    
    if batch.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问此导入批次",
        )
    
    return BatchStatusResponse(
        id=batch.id,
        type=batch.type,
        status=batch.status,
        total_count=batch.total_count,
        success_count=batch.success_count,
        failed_count=batch.failed_count,
        created_at=batch.created_at,
        updated_at=batch.updated_at,
    )
