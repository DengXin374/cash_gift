"""Import service for Excel file parsing and batch import.

This service implements Excel file parsing, validation, and batch import
for gift money records.

Requirements: 4.1, 4.2, 4.3, 4.4, 4.5
"""
import io
import logging
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import List, Optional, Tuple, Dict, Any

from openpyxl import Workbook, load_workbook
from openpyxl.worksheet.worksheet import Worksheet
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.import_batch import ImportBatch
from app.schemas.ledger import CreateRecordRequest
from app.services.ledger_service import LedgerService


logger = logging.getLogger(__name__)


# Expected column headers for Excel import
EXPECTED_HEADERS = ["姓名", "金额", "收/支", "事件类型", "日期", "备注"]
REQUIRED_COLUMNS = ["姓名", "金额", "收/支", "事件类型", "日期"]

# Direction mapping
DIRECTION_MAP = {
    "收": 1,
    "收入": 1,
    "收礼": 1,
    "支": -1,
    "支出": -1,
    "送礼": -1,
    "随礼": -1,
}

# Valid event types
VALID_EVENT_TYPES = ["结婚", "满月", "生日", "乔迁", "丧事", "升学", "其他"]


class ImportServiceError(Exception):
    """Base exception for import service errors."""
    pass


class InvalidFileFormatError(ImportServiceError):
    """Raised when the Excel file format is invalid."""
    pass


class InvalidHeadersError(ImportServiceError):
    """Raised when column headers don't match expected format."""
    pass


class ValidationError(ImportServiceError):
    """Raised when row validation fails."""
    pass


@dataclass
class RowValidationResult:
    """Result of validating a single row."""
    row_number: int
    is_valid: bool
    contact_name: Optional[str] = None
    amount: Optional[Decimal] = None
    direction: Optional[int] = None
    event_type: Optional[str] = None
    event_date: Optional[date] = None
    remark: Optional[str] = None
    errors: List[str] = field(default_factory=list)


@dataclass
class ParseResult:
    """Result of parsing an Excel file."""
    success: bool
    total_rows: int
    valid_rows: int
    invalid_rows: int
    rows: List[RowValidationResult]
    errors: List[str] = field(default_factory=list)


@dataclass
class ImportResult:
    """Result of importing records."""
    success: bool
    total_count: int
    success_count: int
    failed_count: int
    errors: List[str] = field(default_factory=list)


class ImportService:
    """Service for handling Excel import operations."""
    
    def __init__(self, db: AsyncSession):
        """Initialize import service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
        self.ledger_service = LedgerService(db)
    
    def _parse_date(self, value: Any) -> Optional[date]:
        """Parse date from various formats.
        
        Args:
            value: Date value (string, datetime, or date)
            
        Returns:
            Parsed date or None if invalid
        """
        if value is None:
            return None
        
        if isinstance(value, date):
            return value
        
        if isinstance(value, datetime):
            return value.date()
        
        if isinstance(value, str):
            value = value.strip()
            if not value:
                return None
            
            # Try various date formats
            formats = [
                "%Y-%m-%d",
                "%Y/%m/%d",
                "%Y.%m.%d",
                "%Y年%m月%d日",
                "%m/%d/%Y",
                "%d/%m/%Y",
            ]
            for fmt in formats:
                try:
                    return datetime.strptime(value, fmt).date()
                except ValueError:
                    continue
        
        return None
    
    def _parse_amount(self, value: Any) -> Optional[Decimal]:
        """Parse amount from various formats.
        
        Args:
            value: Amount value (string, int, float, or Decimal)
            
        Returns:
            Parsed Decimal or None if invalid
        """
        if value is None:
            return None
        
        try:
            if isinstance(value, Decimal):
                return value
            
            if isinstance(value, (int, float)):
                return Decimal(str(value))
            
            if isinstance(value, str):
                # Remove currency symbols and whitespace
                value = value.strip().replace("¥", "").replace("￥", "").replace(",", "")
                if not value:
                    return None
                return Decimal(value)
        except (InvalidOperation, ValueError):
            return None
        
        return None
    
    def _parse_direction(self, value: Any) -> Optional[int]:
        """Parse direction from various formats.
        
        Args:
            value: Direction value (string or int)
            
        Returns:
            1 for income, -1 for expense, or None if invalid
        """
        if value is None:
            return None
        
        if isinstance(value, int):
            if value in (1, -1):
                return value
            return None
        
        if isinstance(value, str):
            value = value.strip()
            return DIRECTION_MAP.get(value)
        
        return None
    
    def _validate_row(
        self, row_number: int, row_data: Dict[str, Any]
    ) -> RowValidationResult:
        """Validate a single row of data.
        
        Args:
            row_number: Row number (1-indexed)
            row_data: Dictionary of column name to value
            
        Returns:
            RowValidationResult with validation status and parsed values
        """
        errors = []
        
        # Parse contact name
        contact_name = row_data.get("姓名")
        if contact_name:
            contact_name = str(contact_name).strip()
        if not contact_name:
            errors.append("姓名不能为空")
        elif len(contact_name) > 64:
            errors.append("姓名长度不能超过64个字符")
        
        # Parse amount
        amount = self._parse_amount(row_data.get("金额"))
        if amount is None:
            errors.append("金额格式无效")
        elif amount <= 0:
            errors.append("金额必须大于0")
        elif amount > Decimal("999999.99"):
            errors.append("金额不能超过999999.99")
        
        # Parse direction
        direction = self._parse_direction(row_data.get("收/支"))
        if direction is None:
            errors.append("收/支格式无效，请填写'收'或'支'")
        
        # Parse event type
        event_type = row_data.get("事件类型")
        if event_type:
            event_type = str(event_type).strip()
        if not event_type:
            errors.append("事件类型不能为空")
        elif len(event_type) > 32:
            errors.append("事件类型长度不能超过32个字符")
        
        # Parse event date
        event_date = self._parse_date(row_data.get("日期"))
        if event_date is None:
            errors.append("日期格式无效，请使用YYYY-MM-DD格式")
        
        # Parse remark (optional)
        remark = row_data.get("备注")
        if remark:
            remark = str(remark).strip()
            if len(remark) > 255:
                errors.append("备注长度不能超过255个字符")
        else:
            remark = None
        
        return RowValidationResult(
            row_number=row_number,
            is_valid=len(errors) == 0,
            contact_name=contact_name if contact_name else None,
            amount=amount,
            direction=direction,
            event_type=event_type if event_type else None,
            event_date=event_date,
            remark=remark,
            errors=errors,
        )
    
    def parse_excel(self, file_data: bytes) -> ParseResult:
        """Parse Excel file and validate all rows.
        
        Args:
            file_data: Excel file content as bytes
            
        Returns:
            ParseResult with validation results for all rows
            
        Raises:
            InvalidFileFormatError: If file is not a valid Excel file
            InvalidHeadersError: If column headers don't match expected format
        """
        try:
            workbook = load_workbook(io.BytesIO(file_data), read_only=True)
        except Exception as e:
            raise InvalidFileFormatError(f"无法读取Excel文件: {str(e)}")
        
        # Get the first worksheet
        sheet: Worksheet = workbook.active
        if sheet is None:
            raise InvalidFileFormatError("Excel文件没有工作表")
        
        # Read headers from first row
        headers = []
        for cell in sheet[1]:
            value = cell.value
            if value:
                headers.append(str(value).strip())
            else:
                headers.append("")
        
        # Validate headers
        missing_headers = []
        for required in REQUIRED_COLUMNS:
            if required not in headers:
                missing_headers.append(required)
        
        if missing_headers:
            raise InvalidHeadersError(
                f"缺少必需的列: {', '.join(missing_headers)}。"
                f"请确保Excel文件包含以下列: {', '.join(EXPECTED_HEADERS)}"
            )
        
        # Create header index mapping
        header_index = {h: i for i, h in enumerate(headers)}
        
        # Parse all data rows
        rows: List[RowValidationResult] = []
        total_rows = 0
        valid_rows = 0
        invalid_rows = 0
        
        for row_idx, row in enumerate(sheet.iter_rows(min_row=2, values_only=True), start=2):
            # Skip empty rows
            if not any(cell for cell in row):
                continue
            
            total_rows += 1
            
            # Build row data dictionary
            row_data = {}
            for header in EXPECTED_HEADERS:
                if header in header_index:
                    idx = header_index[header]
                    if idx < len(row):
                        row_data[header] = row[idx]
                    else:
                        row_data[header] = None
                else:
                    row_data[header] = None
            
            # Validate row
            result = self._validate_row(row_idx, row_data)
            rows.append(result)
            
            if result.is_valid:
                valid_rows += 1
            else:
                invalid_rows += 1
        
        workbook.close()
        
        return ParseResult(
            success=invalid_rows == 0 and total_rows > 0,
            total_rows=total_rows,
            valid_rows=valid_rows,
            invalid_rows=invalid_rows,
            rows=rows,
            errors=[] if total_rows > 0 else ["Excel文件没有数据行"],
        )
    
    async def create_import_batch(
        self, user_id: int, file_url: Optional[str] = None
    ) -> ImportBatch:
        """Create a new import batch for tracking.
        
        Args:
            user_id: User ID
            file_url: Optional URL to the uploaded file
            
        Returns:
            Newly created ImportBatch
        """
        batch = ImportBatch(
            user_id=user_id,
            type="excel",
            status="pending",
            file_url=file_url,
        )
        self.db.add(batch)
        await self.db.flush()
        await self.db.refresh(batch)
        return batch
    
    async def import_records(
        self,
        user_id: int,
        batch_id: int,
        rows: List[RowValidationResult],
    ) -> ImportResult:
        """Import validated records into the database.
        
        Args:
            user_id: User ID
            batch_id: Import batch ID
            rows: List of validated rows to import
            
        Returns:
            ImportResult with import statistics
        """
        from sqlalchemy import select
        
        # Get the batch
        result = await self.db.execute(
            select(ImportBatch).where(ImportBatch.id == batch_id)
        )
        batch = result.scalar_one_or_none()
        
        if not batch:
            return ImportResult(
                success=False,
                total_count=len(rows),
                success_count=0,
                failed_count=len(rows),
                errors=["Import batch not found"],
            )
        
        if batch.user_id != user_id:
            return ImportResult(
                success=False,
                total_count=len(rows),
                success_count=0,
                failed_count=len(rows),
                errors=["Access denied"],
            )
        
        success_count = 0
        failed_count = 0
        errors = []
        
        for row in rows:
            if not row.is_valid:
                failed_count += 1
                errors.append(f"第{row.row_number}行: {', '.join(row.errors)}")
                continue
            
            try:
                # Create record request
                create_request = CreateRecordRequest(
                    contact_name=row.contact_name,
                    direction=row.direction,
                    amount=row.amount,
                    event_type=row.event_type,
                    event_date=row.event_date,
                    remark=row.remark,
                    channel="excel",
                )
                
                # Create the record
                await self.ledger_service.create_record(
                    user_id=user_id,
                    request=create_request,
                )
                success_count += 1
                
            except Exception as e:
                failed_count += 1
                errors.append(f"第{row.row_number}行: 导入失败 - {str(e)}")
                logger.warning(f"Failed to import row {row.row_number}: {e}")
        
        # Update batch status
        batch.total_count = len(rows)
        batch.success_count = success_count
        batch.failed_count = failed_count
        batch.status = "success" if failed_count == 0 else (
            "partial" if success_count > 0 else "failed"
        )
        await self.db.flush()
        
        return ImportResult(
            success=success_count > 0,
            total_count=len(rows),
            success_count=success_count,
            failed_count=failed_count,
            errors=errors,
        )
    
    def generate_template(self) -> bytes:
        """Generate an Excel template file for import.
        
        Returns:
            Excel file content as bytes
        """
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "礼金记录"
        
        # Write headers
        for col, header in enumerate(EXPECTED_HEADERS, start=1):
            sheet.cell(row=1, column=col, value=header)
        
        # Write example row
        example_data = ["张三", 500, "支", "结婚", "2025-01-15", "同事婚礼"]
        for col, value in enumerate(example_data, start=1):
            sheet.cell(row=2, column=col, value=value)
        
        # Adjust column widths
        column_widths = [12, 10, 8, 12, 12, 20]
        for col, width in enumerate(column_widths, start=1):
            sheet.column_dimensions[chr(64 + col)].width = width
        
        # Save to bytes
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
