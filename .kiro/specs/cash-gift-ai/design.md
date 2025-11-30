# Design Document: 礼金记 AI 版

## Overview

「礼金记 AI 版」是一款基于大语言模型的智能礼金管理系统，采用前后端分离架构，包含微信小程序、后台管理Web端和FastAPI后端服务三大组件。系统通过集成LLM和OCR能力，实现自然语言录入、智能查询和礼簿扫描等核心功能。

### 技术栈

- **前端**: 微信小程序 (uni-app) + Vue3 Admin (Element Plus)
- **后端**: Python FastAPI + SQLAlchemy + Alembic
- **数据库**: PostgreSQL + Redis
- **AI服务**: KIMI API (LLM) + 腾讯云OCR (通用印刷体识别/表格识别) 
- **部署**: Docker + Docker Compose + Nginx

## Architecture

```mermaid
graph TB
    subgraph "客户端层"
        MP[微信小程序]
        Admin[后台管理Web]
    end
    
    subgraph "网关层"
        Nginx[Nginx反向代理]
        BFF[BFF聚合层]
    end
    
    subgraph "业务服务层"
        UserSvc[User Service]
        LedgerSvc[Ledger Service]
        ContactSvc[Contact Service]
        StatsSvc[Stats Service]
        ImportSvc[Import/Export Service]
        ShareSvc[Share Service]
    end
    
    subgraph "AI能力层"
        AIOrch[AI Orchestration]
        LLM[KIMI LLM API]
        OCR[腾讯云OCR Service]
    end
    
    subgraph "数据层"
        PG[(PostgreSQL)]
        Redis[(Redis Cache)]
        OSS[对象存储]
    end
    
    MP --> Nginx
    Admin --> Nginx
    Nginx --> BFF
    BFF --> UserSvc
    BFF --> LedgerSvc
    BFF --> ContactSvc
    BFF --> StatsSvc
    BFF --> ImportSvc
    BFF --> ShareSvc
    LedgerSvc --> AIOrch
    ImportSvc --> AIOrch
    AIOrch --> LLM
    AIOrch --> OCR
    UserSvc --> PG
    LedgerSvc --> PG
    ContactSvc --> PG
    StatsSvc --> PG
    ShareSvc --> PG
    StatsSvc --> Redis
    ImportSvc --> OSS
```

### 分层职责

1. **客户端层**: 用户交互界面，负责数据展示和用户输入
2. **网关层**: 统一入口，负责路由、鉴权、限流
3. **业务服务层**: 核心业务逻辑，按领域划分模块
4. **AI能力层**: 封装LLM和OCR调用，提供统一AI接口
5. **数据层**: 数据持久化和缓存

## Components and Interfaces

### 1. User Service (用户服务)

**职责**: 用户认证、授权、信息管理

**接口定义**:

```python
# POST /api/v1/auth/wechat-login
class WechatLoginRequest(BaseModel):
    code: str  # 微信授权码

class WechatLoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: UserInfo

# GET /api/v1/users/me
class UserInfo(BaseModel):
    id: int
    openid: str
    nickname: str
    avatar_url: str
    created_at: datetime

# POST /api/v1/auth/refresh
class RefreshTokenRequest(BaseModel):
    refresh_token: str
```

### 2. Ledger Service (账本服务)

**职责**: 礼金记录的增删改查

**接口定义**:

```python
# POST /api/v1/ledger/records
class CreateRecordRequest(BaseModel):
    contact_id: Optional[int]
    contact_name: str
    direction: int  # 1=收入, -1=支出
    amount: Decimal
    event_type: str
    event_date: date
    remark: Optional[str]
    channel: str  # manual/ai_text/ocr/excel

# GET /api/v1/ledger/records
class RecordListRequest(BaseModel):
    page: int = 1
    page_size: int = 20
    direction: Optional[int]
    event_type: Optional[str]
    contact_name: Optional[str]
    start_date: Optional[date]
    end_date: Optional[date]

# PUT /api/v1/ledger/records/{record_id}
# DELETE /api/v1/ledger/records/{record_id}

# POST /api/v1/ledger/parse-text
class ParseTextRequest(BaseModel):
    text: str  # 自然语言输入

class ParseTextResponse(BaseModel):
    success: bool
    data: Optional[ParsedRecord]
    confidence: float
    missing_fields: List[str]
```

### 3. Contact Service (联系人服务)

**职责**: 联系人管理、关系网络

**接口定义**:

```python
# GET /api/v1/contacts
# POST /api/v1/contacts
# PUT /api/v1/contacts/{contact_id}
# DELETE /api/v1/contacts/{contact_id}

class ContactInfo(BaseModel):
    id: int
    name: str
    relation_type: Optional[str]
    phone: Optional[str]
    note: Optional[str]
    total_income: Decimal
    total_expense: Decimal
    net_balance: Decimal
    record_count: int

# POST /api/v1/contacts/merge
class MergeContactsRequest(BaseModel):
    source_ids: List[int]
    target_id: int
```

### 4. Stats Service (统计服务)

**职责**: 数据统计、报表生成

**接口定义**:

```python
# GET /api/v1/stats/summary
class StatsSummary(BaseModel):
    total_income: Decimal
    total_expense: Decimal
    net_balance: Decimal
    record_count: int
    period: str  # year/month/all

# GET /api/v1/stats/monthly-trend
class MonthlyTrend(BaseModel):
    month: str
    income: Decimal
    expense: Decimal

# GET /api/v1/stats/event-distribution
class EventDistribution(BaseModel):
    event_type: str
    amount: Decimal
    percentage: float

# GET /api/v1/stats/top-contacts
class TopContact(BaseModel):
    contact_id: int
    contact_name: str
    total_amount: Decimal
    record_count: int
```

### 5. Share Service (共享服务)

**职责**: 家庭数据共享管理

**接口定义**:

```python
# POST /api/v1/share/invite
class CreateInviteResponse(BaseModel):
    invite_code: str
    expires_at: datetime

# POST /api/v1/share/accept
class AcceptInviteRequest(BaseModel):
    invite_code: str

# GET /api/v1/share/relations
class ShareRelation(BaseModel):
    id: int
    sharer_id: int
    sharer_nickname: str
    viewer_id: int
    viewer_nickname: str
    created_at: datetime

# DELETE /api/v1/share/relations/{relation_id}

# GET /api/v1/share/shared-data/{sharer_id}/records
# 获取被分享者的礼金记录（只读）
```

### 6. Import/Export Service (导入导出服务)

**职责**: Excel导入、OCR扫描、数据导出

**接口定义**:

```python
# POST /api/v1/import/excel
# 上传Excel文件，返回解析预览

# POST /api/v1/import/excel/confirm
class ConfirmImportRequest(BaseModel):
    batch_id: int
    selected_rows: List[int]

# POST /api/v1/import/ocr
# 上传礼簿图片，返回OCR识别结果

# POST /api/v1/import/ocr/confirm
class ConfirmOCRRequest(BaseModel):
    batch_id: int
    records: List[ParsedRecord]

# POST /api/v1/export/excel
class ExportResponse(BaseModel):
    download_url: str
    expires_at: datetime
```

### 7. AI Orchestration Service (AI协调服务)

**职责**: 封装LLM和OCR调用

**内部接口**:

```python
# 自然语言解析
async def parse_ledger_text(text: str, user_context: dict) -> ParsedRecord

# 智能查询
async def process_query(question: str, user_id: int) -> QueryResponse

# OCR识别 (使用腾讯云OCR)
async def recognize_ledger_image(image_path: str) -> List[ParsedRecord]
```

**腾讯云OCR集成说明**:

```python
from tencentcloud.common import credential
from tencentcloud.common.profile.client_profile import ClientProfile
from tencentcloud.common.profile.http_profile import HttpProfile
from tencentcloud.ocr.v20181119 import ocr_client, models
import base64

class OCRService:
    def __init__(self, secret_id: str, secret_key: str, region: str = "ap-guangzhou"):
        # 初始化腾讯云OCR客户端
        cred = credential.Credential(secret_id, secret_key)
        http_profile = HttpProfile()
        http_profile.endpoint = "ocr.tencentcloudapi.com"
        client_profile = ClientProfile()
        client_profile.httpProfile = http_profile
        self.client = ocr_client.OcrClient(cred, region, client_profile)
    
    async def recognize_image(self, image_path: str) -> List[str]:
        """使用通用印刷体识别图片中的文字"""
        with open(image_path, "rb") as f:
            image_base64 = base64.b64encode(f.read()).decode()
        
        req = models.GeneralBasicOCRRequest()
        req.ImageBase64 = image_base64
        
        resp = self.client.GeneralBasicOCR(req)
        # 返回识别到的文字列表
        return [item.DetectedText for item in resp.TextDetections]
    
    async def recognize_ledger(self, image_path: str) -> List[dict]:
        """识别礼簿图片，返回结构化数据"""
        raw_texts = await self.recognize_image(image_path)
        # 将原始文本发送给LLM进行结构化处理
        return await self.parse_with_llm(raw_texts)
```

## Data Models

### 数据库表设计

```sql
-- 用户表
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    openid VARCHAR(64) UNIQUE NOT NULL,
    unionid VARCHAR(64),
    nickname VARCHAR(64),
    avatar_url VARCHAR(512),
    mobile VARCHAR(20),
    status SMALLINT DEFAULT 1,  -- 1=正常, 0=禁用
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 联系人表
CREATE TABLE contacts (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    name VARCHAR(64) NOT NULL,
    relation_type VARCHAR(32),
    phone VARCHAR(20),
    note VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(user_id, name)
);
CREATE INDEX idx_contacts_user_id ON contacts(user_id);

-- 礼金记录表
CREATE TABLE ledger_records (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    contact_id BIGINT REFERENCES contacts(id),
    direction SMALLINT NOT NULL,  -- 1=收入, -1=支出
    amount DECIMAL(10,2) NOT NULL,
    event_type VARCHAR(32) NOT NULL,
    event_date DATE NOT NULL,
    channel VARCHAR(32) NOT NULL,  -- manual/ai_text/ocr/excel
    remark VARCHAR(255),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_ledger_user_date ON ledger_records(user_id, event_date DESC);
CREATE INDEX idx_ledger_user_contact ON ledger_records(user_id, contact_id);

-- 分享关系表
CREATE TABLE share_relations (
    id BIGSERIAL PRIMARY KEY,
    sharer_id BIGINT NOT NULL REFERENCES users(id),
    viewer_id BIGINT NOT NULL REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(sharer_id, viewer_id)
);

-- 分享邀请码表
CREATE TABLE share_invites (
    id BIGSERIAL PRIMARY KEY,
    sharer_id BIGINT NOT NULL REFERENCES users(id),
    invite_code VARCHAR(32) UNIQUE NOT NULL,
    expires_at TIMESTAMP NOT NULL,
    used_at TIMESTAMP,
    used_by BIGINT REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 导入批次表
CREATE TABLE import_batches (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(id),
    type VARCHAR(32) NOT NULL,  -- ocr/excel
    status VARCHAR(32) NOT NULL,  -- pending/processing/success/failed
    file_url VARCHAR(512),
    total_count INT DEFAULT 0,
    success_count INT DEFAULT 0,
    failed_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 后台管理员表
CREATE TABLE admin_users (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(64) UNIQUE NOT NULL,
    password_hash VARCHAR(128) NOT NULL,
    nickname VARCHAR(64),
    role_id BIGINT,
    status SMALLINT DEFAULT 1,
    last_login_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 角色表
CREATE TABLE roles (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(64) UNIQUE NOT NULL,
    description VARCHAR(255),
    permissions JSONB,  -- 权限列表
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 系统配置表
CREATE TABLE system_configs (
    id BIGSERIAL PRIMARY KEY,
    config_key VARCHAR(64) UNIQUE NOT NULL,
    config_value TEXT,
    description VARCHAR(255),
    updated_by BIGINT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- AI请求日志表
CREATE TABLE ai_request_logs (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT,
    request_type VARCHAR(32),  -- parse_text/query/ocr
    input_summary TEXT,
    output_summary TEXT,
    latency_ms INT,
    success BOOLEAN,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Pydantic Models

```python
from pydantic import BaseModel
from decimal import Decimal
from datetime import date, datetime
from typing import Optional, List

class LedgerRecord(BaseModel):
    id: int
    user_id: int
    contact_id: Optional[int]
    contact_name: str
    direction: int
    amount: Decimal
    event_type: str
    event_date: date
    channel: str
    remark: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class ParsedRecord(BaseModel):
    contact_name: str
    direction: int
    amount: Decimal
    event_type: str
    event_date: date
    remark: Optional[str]
    confidence: float = 1.0

class ShareRelation(BaseModel):
    id: int
    sharer_id: int
    sharer_nickname: str
    viewer_id: int
    viewer_nickname: str
    is_owner: bool  # 当前用户是否为数据所有者
    created_at: datetime
```

## Correctness Properties

*A property is a characteristic or behavior that should hold true across all valid executions of a system-essentially, a formal statement about what the system should do. Properties serve as the bridge between human-readable specifications and machine-verifiable correctness guarantees.*

Based on the prework analysis, the following correctness properties have been identified:

### Property 1: JWT Token Validity
*For any* valid user credentials, the User_Service SHALL generate a JWT token that can be decoded to retrieve the original user_id, and the token SHALL be rejected after expiration.
**Validates: Requirements 1.4, 1.5**

### Property 2: Natural Language Parsing Round-Trip
*For any* valid ParsedRecord object, serializing to JSON and deserializing back SHALL produce an equivalent ParsedRecord object with identical field values.
**Validates: Requirements 2.6, 2.7**

### Property 3: AI Parser Extracts Required Fields
*For any* natural language input containing name, amount, and event description, the AI_Parser SHALL extract all required fields (contact_name, amount, direction, event_type, event_date) with non-null values.
**Validates: Requirements 2.1**

### Property 4: Missing Field Detection
*For any* natural language input missing either name or amount, the AI_Parser SHALL return an error response with the missing_fields list containing the appropriate field names.
**Validates: Requirements 2.5**

### Property 5: Record Creation Integrity
*For any* confirmed ParsedRecord, the Ledger_Service SHALL create a database record where all fields match the input values exactly.
**Validates: Requirements 2.4**

### Property 6: Batch Import Consistency
*For any* list of confirmed records from OCR or Excel import, the total number of successfully inserted records plus failed records SHALL equal the original list length.
**Validates: Requirements 3.4, 4.4**

### Property 7: Record List Ordering
*For any* user's record list query without explicit sorting, the returned records SHALL be ordered by event_date in descending order (newest first).
**Validates: Requirements 5.1**

### Property 8: Filter Correctness
*For any* filter criteria applied to record queries, all returned records SHALL satisfy every specified filter condition (direction, event_type, contact_name, date_range).
**Validates: Requirements 5.2**

### Property 9: Edit Audit Trail
*For any* record edit operation, the updated_at timestamp SHALL be greater than the previous updated_at value, and all modified fields SHALL reflect the new values.
**Validates: Requirements 5.3**

### Property 10: Deletion Completeness
*For any* confirmed record deletion, subsequent queries for that record_id SHALL return 404 Not Found.
**Validates: Requirements 5.5**

### Property 11: Contact Auto-Creation
*For any* new gift record with a contact_name not existing in the user's contacts, the Contact_Service SHALL automatically create a new contact entry with that name.
**Validates: Requirements 7.1**

### Property 12: Contact Balance Calculation
*For any* contact, the net_balance SHALL equal the sum of all related records where (direction * amount) is aggregated, matching total_income - total_expense.
**Validates: Requirements 7.2**

### Property 13: Contact Merge Integrity
*For any* contact merge operation, all ledger_records previously linked to source contacts SHALL be updated to reference the target contact_id, and source contacts SHALL be deleted.
**Validates: Requirements 7.4**

### Property 14: Stats Calculation Accuracy
*For any* user and time period, the Stats_Service totals SHALL equal the sum of all matching ledger_records: total_income = SUM(amount WHERE direction=1), total_expense = SUM(amount WHERE direction=-1).
**Validates: Requirements 8.1, 8.2, 8.3**

### Property 15: Top Contacts Ranking
*For any* top contacts query, the returned list SHALL be ordered by total transaction amount in descending order, and the list length SHALL not exceed the specified limit.
**Validates: Requirements 8.4**

### Property 16: Data Isolation Enforcement
*For any* API request with authenticated user_id, all returned ledger_records SHALL have user_id matching the authenticated user, and no records from other users SHALL be included.
**Validates: Requirements 14.1, 14.2, 14.4, 14.5**

### Property 17: Cross-User Access Denial
*For any* API request attempting to access resources belonging to a different user_id (without share permission), the system SHALL return HTTP 403 Forbidden.
**Validates: Requirements 14.3**

### Property 18: Share Invitation Expiration
*For any* share invitation code, acceptance attempts after expires_at SHALL be rejected, and acceptance before expires_at with valid code SHALL succeed.
**Validates: Requirements 15.1, 15.2**

### Property 19: Shared Data Read-Only
*For any* shared data access by a viewer (non-owner), write operations (create, update, delete) SHALL be rejected with HTTP 403 Forbidden.
**Validates: Requirements 15.4, 15.6**

### Property 20: Share Revocation Immediacy
*For any* share relation revocation, subsequent data access attempts by the former viewer SHALL be denied immediately.
**Validates: Requirements 15.5**

### Property 21: Admin Permission Enforcement
*For any* admin user action, the system SHALL verify the user's role permissions before execution, and unauthorized actions SHALL be denied and logged.
**Validates: Requirements 12.3, 12.4**

### Property 22: User Status Enforcement
*For any* disabled user (status=0), login attempts SHALL be rejected and API requests with their token SHALL return HTTP 401 Unauthorized.
**Validates: Requirements 10.3, 10.4**

## UI Design Specification

基于 `UI设计规范.md` 文档，以下是界面设计的完整规范：

### 设计调性

- **产品角色**: 智能礼金管家 + 人情关系档案馆
- **三大关键词**: 亲和温暖（人情味）、清晰可信（记账感）、简单不吓人（长辈友好）
- **视觉基调**: 新中式喜庆 + 轻金融科技
- **情绪氛围**: 安心、体面、靠谱、帮我记住人情的"好帮手"

### 配色体系

```css
/* 品牌色 */
--brand-red: #D8322C;        /* 主品牌色-礼金红 */
--brand-gold: #F5A623;       /* 辅助品牌色-金（用于图标点缀、重要徽章） */
--brand-gradient: linear-gradient(135deg, #D8322C, #F26D3D);

/* 功能语义色 */
--income-green: #1ABC73;     /* 收入-绿色 */
--expense-red: #F0453A;      /* 支出-红色（略亮于品牌红以便区分） */
--success-green: #16A085;    /* 成功 */
--warning-orange: #F39C12;   /* 警告 */
--error-red: #E53935;        /* 错误 */

/* 中性灰阶 */
--gray-900: #1F2933;         /* 主标题、金额 */
--gray-800: #323F4B;         /* 二级标题、列表主文本 */
--gray-700: #3E4C59;         /* 三级文本 */
--gray-600: #52606D;         /* 辅助说明文字 */
--gray-500: #7B8794;         /* 占位符文字 */
--gray-300: #CBD2D9;         /* 线条、边框 */
--gray-200: #E4E7EB;         /* 输入框默认边框 */
--gray-100: #E4E7EB;         /* 卡片背景/分组背景 */
--gray-050: #F5F7FA;         /* 页面背景 */
```

### 字体规范

```css
/* 字体族 */
font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Microsoft YaHei", sans-serif;

/* 字号层级 */
--font-h1: 22px;             /* 页面大标题，行高30px */
--font-h2: 18px;             /* 区块标题，行高26px */
--font-h3: 16px;             /* 列表主信息，行高24px */
--font-body: 14px;           /* 主体文本，行高22px */
--font-caption: 12px;        /* 说明文字，行高18px */
--font-amount: 20px;         /* 金额突出，行高28px */

/* 字重建议 */
/* 数字金额 & 主标题：Medium / Semibold */
/* 一般文字：Regular */
/* 辅助说明：Regular + 低对比度灰色 */
```

### 间距与圆角

```css
/* 间距系统 (8pt基准) */
--spacing-page: 16px;        /* 页面内边距 */
--spacing-card: 12px 16px;   /* 卡片内边距 */
--spacing-item: 8px;         /* 列表项间距 */
--spacing-section: 24px;     /* 模块区块间距 */

/* 圆角 */
--radius-card: 12px;         /* 主卡片 */
--radius-button: 24px;       /* 按钮(pill形) */
--radius-input: 10px;        /* 输入框 */
--radius-tag: 16px;          /* 标签 */

/* 阴影 */
--shadow-card: 0 4px 10px rgba(15, 23, 42, 0.06);
```

### 核心组件规范

#### 按钮组件

```css
/* 主按钮 */
.btn-primary {
    background: var(--brand-red);
    color: #FFFFFF;
    border-radius: var(--radius-button);
    padding: 12px 24px;
    font-size: var(--font-body);
}
.btn-primary:active {
    /* Pressed：降低亮度或增加阴影 */
}
.btn-primary:disabled {
    background: var(--gray-300);
    color: var(--gray-500);
}

/* 次按钮 */
.btn-secondary {
    background: #FFFFFF;
    color: var(--brand-red);
    border: 1px solid var(--brand-red);
    border-radius: var(--radius-button);
}

/* 文本按钮 */
.btn-text {
    background: transparent;
    color: var(--gray-600);
    border: none;
}
```

#### 输入框组件

```css
/* 通用输入框 */
.input-field {
    height: 44px;
    border: 1px solid var(--gray-200);
    border-radius: var(--radius-input);
    background: var(--gray-050);
    font-size: var(--font-body);
}
.input-field:focus {
    border-color: var(--brand-red);
    box-shadow: 0 0 0 2px rgba(216, 50, 44, 0.1);
}
.input-field.error {
    border-color: var(--error-red);
}

/* 自然语言大输入框 */
.input-natural-language {
    width: 100%;
    min-height: 120px;
    padding: 16px;
}
/* 占位文案: "用一句话描述：比如『昨天给张三结婚随了 500 元』" */
```

#### 记录卡片组件

```
┌─────────────────────────────────────────┐
│ [头像] 张三        结婚 Tag              │
│        2025-01-15 · 备注摘要...         │
│                              -¥800      │
│                               支出       │
└─────────────────────────────────────────┘
```

- 左侧头像: 自动生成首字母或联系人头像
- 收入金额: `var(--income-green)` + 前缀 "+"
- 支出金额: `var(--expense-red)` + 前缀 "-"
- 金额字号: 18-20px
- 卡片背景: 白色，阴影轻微
- 卡片间距: 8px

#### 标签组件

```css
/* 通用标签样式 */
.tag {
    padding: 4px 8px;
    border-radius: var(--radius-tag);
    font-size: var(--font-caption);
}

/* 事件类型标签 */
.tag-event {
    background: var(--gray-050);
    color: var(--gray-700);
}

/* 关系标签（亲戚/同事/同学/朋友/重要往来） */
.tag-relation {
    background: var(--gray-050);
    color: var(--gray-700);
}

/* 待回礼标签 */
.tag-pending {
    background: #FFF7E6;
    color: var(--warning-orange);
}

/* 已回礼标签 */
.tag-completed {
    background: #E6F8F0;
    color: var(--income-green);
}

/* 重要关系/老朋友徽章 */
.tag-important {
    background: rgba(245, 166, 35, 0.1);
    color: var(--brand-gold);
}
```

### 页面布局规范

#### 顶部导航栏

- 左侧: 页面标题（H2）
- 右侧: 常规图标（"+"快速记一笔、问号帮助、筛选等）
- 背景: 纯白或浅渐变（灰白 → 品牌红，透明度低）

#### 小程序底部导航

| Tab | 图标 | 文字 |
|-----|------|------|
| 首页 | home | 首页 |
| 记录 | list | 记录 |
| 统计 | chart | 统计 |
| 我的 | user | 我的 |

- 未选中: 图标+文字 `var(--gray-600)`
- 选中: 图标+文字 `var(--brand-red)`
- 图标风格: 线性简约 (outline)，线宽1.5px

#### 首页结构

1. **顶部欢迎语**: "早上好，今天还没记礼金哦～"（当前时间段 + 用户昵称）
2. **主信息卡片**: 今年/本月 收入/支出/净差（品牌渐变背景 + 白色数字）
3. **快速入口区**: 
   - 大按钮「记一笔」（自然语言）
   - 辅助入口: 扫描礼簿 / 导入Excel / 智能查询
4. **最近记录**: 卡片列表预览
5. **底部Tab Bar**

### 核心页面UX流程

#### 智能记录添加（自然语言）

流程: 输入 → AI解析 → 结果确认卡片 → 用户微调 → 保存成功Toast

**确认卡片UI**:
- 顶部提示: "我们识别到一条礼金记录，请确认"
- 中部: 字段表（标签+值）：姓名、事件、日期、金额、收/支
- 底部: 左「返回修改」文本按钮，右「确认保存」主按钮

**异常处理**:
- 解析不完整: 高亮缺失字段，红色提示"需要补充金额后才能保存"，自动聚焦到对应输入框
- 多条记录识别错误: 提供"合并为一条"选项

#### 礼簿扫描（OCR + 批量确认）

**页面结构**:
1. 拍照/选图区域
   - 引导文案: "建议一次拍一页，保证文字清晰"
   - 点击「开始识别」后，显示Loading状态 + 步骤进度
2. 识别结果页面
   - 表格列表（姓名/金额/备注）
   - 每行可点击进入编辑页
   - 顶部显示识别成功条数 + 疑似有问题条数
   - 底部按钮: "全选删除"、"确认导入"

**UX细节**:
- 识别失败时，给出「重新拍一张」和「改用Excel导入」两个退路
- 按钮文案口语化: "看起来没问题，导入这 XX 条记录"

#### 智能查询 & 对话式结果

**查询输入框**:
- 位置: "统计/查询"页顶部
- 提示语: "你可以问：'我去年随出去多少礼金？' 或 '张三和我的人情账'"

**结果展示**:
- 自然语言回答（对话气泡样式）: "您与张三一共有3笔往来，目前您净支出200元。"
- 下方附带"查看明细"按钮 → 跳转到过滤后的记录列表
- 支持追问: 「那李四呢？」同一页面保持聊天上下文

#### 统计页面图表

**本年收支总览 - 柱状图**:
- X轴: 月份
- Y轴: 金额
- 收入柱: Income Green
- 支出柱: Expense Red

**事件类型分布 - 饼图/环图**:
- 每个类型对应中度饱和颜色

**Top往来对象 - 横向条形图**:
- 只列前5名，避免信息负担

**通用规范**:
- 背景统一白色，图表外部有圆角卡片包裹
- 金额标注尽量用整百/整千

#### 个人中心 & 安全感设计

**模块**:
- 我的信息（头像、昵称）
- 数据功能: 导出Excel、手动备份
- 个性化设置: 显示单位（元/千元）、主题
- 安全相关: 隐私说明、数据加密备份说明

**安全感提示**:
- 导入/扫描等操作成功后: "已安全保存到云端，可随时在任意手机恢复。"

### 后台管理系统UI规范

- **主色**: 沿用Brand Red，整体更多使用Gray + 少量红
- **布局**: 左侧侧边栏 + 顶部导航 + 内容区卡片
- **图表**: 采用品牌红 + 功能色，统一Legend
- **表格**: 行高40-48px，奇偶行浅色区分，支持悬停高亮

### 微交互规范

```javascript
// Loading状态
const loadingText = "正在为你算清这笔人情账…";

// 空状态
const emptyText = "这里还空空的，记一笔试试吧。";
// 首页空数据: 显示空状态插画 + "先记下第一笔礼金吧"

// 成功Toast (1.5-2秒自动消失)
const successToast = "已记好 👍";
const importSuccessToast = "导入成功，新增 XX 条记录";

// 删除确认弹窗
// 按钮排列: 左"取消"，右"确认删除（红色按钮）"

// 下拉刷新
// 首页下拉刷新: 刷新统计 + 最新记录
```

## Error Handling

### 错误码设计

```python
class ErrorCode:
    # 通用错误 1xxx
    SUCCESS = 0
    INVALID_PARAMS = 1001
    UNAUTHORIZED = 1002
    FORBIDDEN = 1003
    NOT_FOUND = 1004
    INTERNAL_ERROR = 1005
    
    # 业务错误 2xxx
    RECORD_NOT_FOUND = 2001
    CONTACT_NOT_FOUND = 2002
    DUPLICATE_CONTACT = 2003
    INVALID_AMOUNT = 2004
    INVALID_DATE = 2005
    IMPORT_FAILED = 2006
    EXPORT_FAILED = 2007
    SHARE_CODE_EXPIRED = 2008
    SHARE_CODE_INVALID = 2009
    ALREADY_SHARED = 2010
    
    # AI错误 3xxx
    AI_PARSE_FAILED = 3001
    AI_TIMEOUT = 3002
    AI_QUOTA_EXCEEDED = 3003
    OCR_FAILED = 3004
    OCR_LOW_QUALITY = 3005
```

### 统一响应格式

```python
class APIResponse(BaseModel):
    code: int = 0
    message: str = "success"
    data: Optional[Any] = None

class ErrorResponse(BaseModel):
    code: int
    message: str
    details: Optional[dict] = None
```

### 异常处理策略

1. **AI服务降级**: 当LLM服务不可用时，引导用户使用手动表单录入
2. **OCR失败重试**: OCR识别失败时，提示用户重新拍照或使用Excel导入
3. **数据库事务**: 批量操作使用事务，失败时完整回滚
4. **限流保护**: API限流防止滥用，超限返回429状态码

## Testing Strategy

### 测试框架选择

- **单元测试**: pytest
- **属性测试**: hypothesis (Python PBT库)
- **API测试**: pytest + httpx
- **前端测试**: Jest + Vue Test Utils

### 单元测试覆盖

1. **Service层测试**: 测试各Service的核心业务逻辑
2. **数据验证测试**: 测试Pydantic模型的验证规则
3. **工具函数测试**: 测试日期解析、金额格式化等工具函数

### 属性测试策略

使用 hypothesis 库实现属性测试，每个属性测试运行至少100次迭代。

```python
from hypothesis import given, strategies as st, settings

# 示例：Property 2 - JSON序列化往返测试
@settings(max_examples=100)
@given(st.builds(ParsedRecord, 
    contact_name=st.text(min_size=1, max_size=64),
    direction=st.sampled_from([1, -1]),
    amount=st.decimals(min_value=0.01, max_value=999999.99),
    event_type=st.sampled_from(['结婚', '满月', '生日', '乔迁', '丧事']),
    event_date=st.dates(),
    remark=st.text(max_size=255) | st.none()
))
def test_parsed_record_json_roundtrip(record: ParsedRecord):
    """Feature: cash-gift-ai, Property 2: Natural Language Parsing Round-Trip"""
    json_str = record.model_dump_json()
    restored = ParsedRecord.model_validate_json(json_str)
    assert record == restored
```

### 测试文件组织

```
tests/
├── unit/
│   ├── test_user_service.py
│   ├── test_ledger_service.py
│   ├── test_contact_service.py
│   ├── test_stats_service.py
│   └── test_share_service.py
├── property/
│   ├── test_json_roundtrip.py      # Property 2
│   ├── test_data_isolation.py      # Property 16, 17
│   ├── test_stats_calculation.py   # Property 14, 15
│   ├── test_share_permissions.py   # Property 18, 19, 20
│   └── test_record_operations.py   # Property 5, 7, 8, 9, 10
├── integration/
│   ├── test_auth_flow.py
│   ├── test_record_crud.py
│   └── test_import_export.py
└── conftest.py
```

### 测试数据生成策略

```python
# 生成有效的礼金记录
valid_record_strategy = st.builds(
    CreateRecordRequest,
    contact_name=st.text(min_size=1, max_size=64, alphabet=st.characters(whitelist_categories=('L',))),
    direction=st.sampled_from([1, -1]),
    amount=st.decimals(min_value=Decimal('0.01'), max_value=Decimal('999999.99'), places=2),
    event_type=st.sampled_from(['结婚', '满月', '生日', '乔迁', '丧事', '其他']),
    event_date=st.dates(min_value=date(2000, 1, 1), max_value=date(2030, 12, 31)),
    remark=st.text(max_size=255) | st.none(),
    channel=st.just('manual')
)

# 生成自然语言输入
natural_language_strategy = st.builds(
    lambda name, amount, event, date_str: f"{date_str}给{name}{event}随了{amount}元",
    name=st.text(min_size=2, max_size=10, alphabet=st.characters(whitelist_categories=('L',))),
    amount=st.integers(min_value=100, max_value=10000),
    event=st.sampled_from(['结婚', '满月', '生日', '乔迁']),
    date_str=st.sampled_from(['今天', '昨天', '上周', '上个月'])
)
```
