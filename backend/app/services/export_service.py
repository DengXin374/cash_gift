"""Export service for generating Excel files from ledger records.

This service implements data export functionality for gift money records.

Requirements: 9.1, 9.2
"""
import io
import hashlib
import logging
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import List, Optional, Dict, Any

from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.ledger_record import LedgerRecord
from app.models.contact import Contact


logger = logging.getLogger(__name__)


# Export file expiration time (24 hours)
EXPORT_EXPIRATION_HOURS = 24


@dataclass
class ExportResult:
    """Result of export operation."""
    success: bool
    file_data: Optional[bytes] = None
    filename: str = ""
    record_count: int = 0
    error: Optional[str] = None


class ExportService:
    """Service for handling data export operations."""
    
    def __init__(self, db: AsyncSession):
        """Initialize export service with database session.
        
        Args:
            db: Async database session
        """
        self.db = db
        # In-memory storage for export files (in production, use Redis or object storage)
        self._export_cache: Dict[str, Dict[str, Any]] = {}
    
    async def export_records_to_excel(
        self,
        user_id: int,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> ExportResult:
        """Export user's ledger records to Excel file.
        
        Args:
            user_id: User ID
            start_date: Optional start date filter
            end_date: Optional end date filter
            
        Returns:
            ExportResult with file data and metadata
        """
        try:
            # Build query
            query = (
                select(LedgerRecord, Contact.name.label("contact_name"))
                .outerjoin(Contact, LedgerRecord.contact_id == Contact.id)
                .where(LedgerRecord.user_id == user_id)
            )
            
            if start_date:
                query = query.where(LedgerRecord.event_date >= start_date.date())
            if end_date:
                query = query.where(LedgerRecord.event_date <= end_date.date())
            
            query = query.order_by(desc(LedgerRecord.event_date), desc(LedgerRecord.id))
            
            # Execute query
            result = await self.db.execute(query)
            rows = result.all()
            
            if not rows:
                return ExportResult(
                    success=True,
                    file_data=self._generate_empty_excel(),
                    filename=self._generate_filename(user_id),
                    record_count=0,
                )
            
            # Generate Excel file
            file_data = self._generate_excel(rows)
            
            return ExportResult(
                success=True,
                file_data=file_data,
                filename=self._generate_filename(user_id),
                record_count=len(rows),
            )
            
        except Exception as e:
            logger.error(f"Failed to export records: {e}")
            return ExportResult(
                success=False,
                error=f"导出失败: {str(e)}",
            )
    
    def _generate_filename(self, user_id: int) -> str:
        """Generate a unique filename for export.
        
        Args:
            user_id: User ID
            
        Returns:
            Filename string
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"礼金记录_{timestamp}.xlsx"
    
    def _generate_empty_excel(self) -> bytes:
        """Generate an empty Excel file with headers only.
        
        Returns:
            Excel file content as bytes
        """
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "礼金记录"
        
        headers = ["姓名", "金额", "收/支", "事件类型", "日期", "备注", "录入方式", "创建时间"]
        self._write_headers(sheet, headers)
        
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
    
    def _generate_excel(self, rows: List[Any]) -> bytes:
        """Generate Excel file from query results.
        
        Args:
            rows: List of (LedgerRecord, contact_name) tuples
            
        Returns:
            Excel file content as bytes
        """
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "礼金记录"
        
        # Define headers
        headers = ["姓名", "金额", "收/支", "事件类型", "日期", "备注", "录入方式", "创建时间"]
        self._write_headers(sheet, headers)
        
        # Write data rows
        for row_idx, (record, contact_name) in enumerate(rows, start=2):
            direction_text = "收" if record.direction == 1 else "支"
            channel_text = self._get_channel_text(record.channel)
            
            sheet.cell(row=row_idx, column=1, value=contact_name or "")
            sheet.cell(row=row_idx, column=2, value=float(record.amount))
            sheet.cell(row=row_idx, column=3, value=direction_text)
            sheet.cell(row=row_idx, column=4, value=record.event_type)
            sheet.cell(row=row_idx, column=5, value=record.event_date.strftime("%Y-%m-%d"))
            sheet.cell(row=row_idx, column=6, value=record.remark or "")
            sheet.cell(row=row_idx, column=7, value=channel_text)
            sheet.cell(row=row_idx, column=8, value=record.created_at.strftime("%Y-%m-%d %H:%M:%S"))
            
            # Apply alternating row colors
            if row_idx % 2 == 0:
                fill = PatternFill(start_color="F5F5F5", end_color="F5F5F5", fill_type="solid")
                for col in range(1, len(headers) + 1):
                    sheet.cell(row=row_idx, column=col).fill = fill
        
        # Adjust column widths
        column_widths = [12, 12, 8, 12, 12, 25, 12, 20]
        for col, width in enumerate(column_widths, start=1):
            sheet.column_dimensions[get_column_letter(col)].width = width
        
        # Save to bytes
        output = io.BytesIO()
        workbook.save(output)
        output.seek(0)
        return output.read()
    
    def _write_headers(self, sheet, headers: List[str]) -> None:
        """Write styled headers to worksheet.
        
        Args:
            sheet: Worksheet object
            headers: List of header strings
        """
        header_font = Font(bold=True, color="FFFFFF")
        header_fill = PatternFill(start_color="D8322C", end_color="D8322C", fill_type="solid")
        header_alignment = Alignment(horizontal="center", vertical="center")
        
        for col, header in enumerate(headers, start=1):
            cell = sheet.cell(row=1, column=col, value=header)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = header_alignment
    
    def _get_channel_text(self, channel: str) -> str:
        """Convert channel code to display text.
        
        Args:
            channel: Channel code
            
        Returns:
            Display text
        """
        channel_map = {
            "manual": "手动录入",
            "ai_text": "AI解析",
            "ocr": "扫描识别",
            "excel": "Excel导入",
        }
        return channel_map.get(channel, channel)
    
    def store_export(self, export_id: str, file_data: bytes, filename: str) -> str:
        """Store export file for later download.
        
        Args:
            export_id: Unique export identifier
            file_data: Excel file content
            filename: Original filename
            
        Returns:
            Download URL/token
        """
        expires_at = datetime.now() + timedelta(hours=EXPORT_EXPIRATION_HOURS)
        
        self._export_cache[export_id] = {
            "file_data": file_data,
            "filename": filename,
            "expires_at": expires_at,
        }
        
        return export_id
    
    def get_export(self, export_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve stored export file.
        
        Args:
            export_id: Export identifier
            
        Returns:
            Export data dict or None if not found/expired
        """
        export_data = self._export_cache.get(export_id)
        
        if not export_data:
            return None
        
        # Check expiration
        if datetime.now() > export_data["expires_at"]:
            del self._export_cache[export_id]
            return None
        
        return export_data
    
    def generate_export_id(self, user_id: int) -> str:
        """Generate a unique export ID.
        
        Args:
            user_id: User ID
            
        Returns:
            Unique export ID string
        """
        timestamp = datetime.now().isoformat()
        data = f"{user_id}:{timestamp}"
        return hashlib.sha256(data.encode()).hexdigest()[:32]
    
    def cleanup_expired_exports(self) -> int:
        """Remove expired exports from cache.
        
        Returns:
            Number of removed exports
        """
        now = datetime.now()
        expired_keys = [
            key for key, data in self._export_cache.items()
            if now > data["expires_at"]
        ]
        
        for key in expired_keys:
            del self._export_cache[key]
        
        return len(expired_keys)
