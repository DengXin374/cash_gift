# Requirements Document

## Introduction

「礼金记 AI 版」是一款基于大语言模型的智能礼金管理产品，旨在解决传统礼金记录方式中存在的效率低下、易出错、查询不便等痛点。产品通过自然语言处理（NLP）技术，为用户提供便捷、智能的礼金管理体验。

核心价值主张：**不漏记每一笔人情账，一人一账，让礼金往来清清楚楚，人情关系明明白白！**

产品包含三大组成部分：
1. **微信小程序端** - 面向用户的礼金记录与查询界面
2. **后台管理系统** - 面向运营人员的数据管理与分析平台
3. **后端服务** - 提供业务逻辑、AI能力和数据存储的服务层

## Glossary

- **Gift_Record_System**: 礼金记录管理系统，负责礼金数据的增删改查
- **AI_Parser**: AI解析服务，负责自然语言理解和结构化数据提取
- **User_Service**: 用户服务，负责用户认证、授权和信息管理
- **Ledger_Service**: 账本服务，负责礼金记录的核心业务逻辑
- **Stats_Service**: 统计服务，负责数据统计和报表生成
- **Contact_Service**: 联系人服务，负责联系人和关系网络管理
- **BFF**: Backend For Frontend，为前端提供聚合接口的中间层
- **Direction**: 礼金方向，1表示收入（收礼），-1表示支出（送礼）
- **Event_Type**: 事件类型，如结婚、满月、生日、乔迁、丧事等
- **Confidence**: AI解析结果的置信度，范围0-1

## Requirements

### Requirement 1: 用户认证与授权

**User Story:** As a 用户, I want to 使用微信账号一键登录系统, so that 我可以快速开始使用礼金管理功能而无需注册新账号。

#### Acceptance Criteria

1. WHEN a user clicks the WeChat login button THEN the User_Service SHALL initiate OAuth 2.0 authorization flow and redirect to WeChat authorization page
2. WHEN a user authorizes the application THEN the User_Service SHALL exchange the authorization code for access token and retrieve user profile information
3. WHEN a new user completes authorization THEN the User_Service SHALL create a new user record with openid, unionid, nickname, and avatar_url
4. WHEN an existing user logs in THEN the User_Service SHALL update the last_login_time and return a valid JWT token
5. WHEN the JWT token expires THEN the User_Service SHALL require re-authentication and issue a new token upon successful login

### Requirement 2: 自然语言添加礼金记录

**User Story:** As a 用户, I want to 用一句话描述礼金往来并自动生成记录, so that 我可以快速、便捷地记录每一笔人情账。

#### Acceptance Criteria

1. WHEN a user inputs natural language text describing a gift transaction THEN the AI_Parser SHALL extract structured data including name, event_type, amount, date, and direction
2. WHEN the AI_Parser extracts data with confidence >= 0.8 THEN the Gift_Record_System SHALL display a confirmation card with all extracted fields
3. WHEN the AI_Parser extracts data with confidence < 0.8 THEN the Gift_Record_System SHALL highlight uncertain fields and prompt user for confirmation
4. WHEN a user confirms the extracted data THEN the Ledger_Service SHALL create a new ledger_record with all required fields
5. WHEN the natural language input lacks required information (amount or name) THEN the AI_Parser SHALL return an error indicating missing fields
6. WHEN parsing natural language input THEN the AI_Parser SHALL serialize the result to JSON format for storage and transmission
7. WHEN retrieving parsed results THEN the AI_Parser SHALL deserialize JSON data back to structured objects

### Requirement 3: Excel数据导入

**User Story:** As a 用户, I want to 导入Excel格式的历史礼金数据, so that 我可以将已有的电子记录迁移到系统中。

#### Acceptance Criteria

1. WHEN a user uploads an Excel file THEN the Import_Service SHALL parse the file and validate column headers against the template
2. WHEN parsing completes THEN the Import_Service SHALL display a preview list with validation status for each row
3. WHEN validation errors exist THEN the Import_Service SHALL highlight error rows and display specific error messages
4. WHEN a user confirms import THEN the Ledger_Service SHALL batch insert all valid records and report success/failure counts
5. WHEN the Excel file format is invalid THEN the Import_Service SHALL return an error with download link to the correct template

### Requirement 5: 礼金记录管理

**User Story:** As a 用户, I want to 查看、编辑和删除我的礼金记录, so that 我可以维护准确的人情账目。

#### Acceptance Criteria

1. WHEN a user views the record list THEN the Gift_Record_System SHALL display records in reverse chronological order with pagination
2. WHEN a user applies filters (by name, event_type, direction, date_range) THEN the Gift_Record_System SHALL return only matching records
3. WHEN a user edits a record THEN the Ledger_Service SHALL update the record and maintain audit trail with updated_at timestamp
4. WHEN a user deletes a record THEN the Gift_Record_System SHALL display a confirmation dialog before permanent deletion
5. WHEN a user confirms deletion THEN the Ledger_Service SHALL remove the record from the database

### Requirement 6: 自然语言智能查询

**User Story:** As a 用户, I want to 用自然语言提问查询礼金信息, so that 我可以快速获得人情往来的统计和分析。

#### Acceptance Criteria

1. WHEN a user inputs a query question THEN the AI_Parser SHALL identify query intent and required parameters
2. WHEN query intent is identified THEN the Stats_Service SHALL execute the corresponding database query
3. WHEN query results are retrieved THEN the AI_Parser SHALL generate a natural language summary of the results
4. WHEN displaying results THEN the Gift_Record_System SHALL show both the natural language answer and structured data/charts
5. WHEN no matching records are found THEN the Gift_Record_System SHALL display a friendly message indicating empty results

### Requirement 7: 联系人管理

**User Story:** As a 用户, I want to 管理我的联系人信息和关系标签, so that 我可以更好地组织和追踪人情往来。

#### Acceptance Criteria

1. WHEN a new name appears in a gift record THEN the Contact_Service SHALL automatically create a contact entry
2. WHEN a user views a contact THEN the Contact_Service SHALL display all related gift records and net balance
3. WHEN a user edits contact information THEN the Contact_Service SHALL update name, relation_type, phone, and notes
4. WHEN a user merges duplicate contacts THEN the Contact_Service SHALL consolidate all related records under one contact

### Requirement 8: 数据统计与分析

**User Story:** As a 用户, I want to 查看礼金收支统计和分析图表, so that 我可以了解自己的人情往来状况。

#### Acceptance Criteria

1. WHEN a user views the stats page THEN the Stats_Service SHALL display total income, expense, and net balance for the selected period
2. WHEN displaying monthly trends THEN the Stats_Service SHALL generate a bar chart showing income and expense by month
3. WHEN displaying event distribution THEN the Stats_Service SHALL generate a pie chart showing expense by event_type
4. WHEN displaying top contacts THEN the Stats_Service SHALL list the top 10 contacts by total transaction amount

### Requirement 9: 数据导出与备份

**User Story:** As a 用户, I want to 导出我的礼金数据为Excel文件, so that 我可以备份数据或在其他工具中使用。

#### Acceptance Criteria

1. WHEN a user requests data export THEN the Export_Service SHALL generate an Excel file containing all user records
2. WHEN export completes THEN the Gift_Record_System SHALL provide a download link valid for 24 hours
3. WHEN a user enables auto-backup THEN the System SHALL periodically sync data to cloud storage

### Requirement 10: 后台用户管理

**User Story:** As a 系统管理员, I want to 管理平台用户账号, so that 我可以维护系统安全和处理违规用户。

#### Acceptance Criteria

1. WHEN an admin views user list THEN the Admin_System SHALL display all users with registration info and activity status
2. WHEN an admin searches users THEN the Admin_System SHALL support search by nickname, openid, or registration date
3. WHEN an admin disables a user THEN the User_Service SHALL prevent the user from logging in and accessing data
4. WHEN an admin enables a disabled user THEN the User_Service SHALL restore full access to the user account

### Requirement 11: 后台数据统计

**User Story:** As a 运营人员, I want to 查看平台整体运营数据, so that 我可以了解产品使用情况并做出运营决策。

#### Acceptance Criteria

1. WHEN an admin views the dashboard THEN the Admin_System SHALL display DAU, MAU, new users, and retention rate
2. WHEN an admin views feature usage THEN the Admin_System SHALL show usage statistics for each core feature
3. WHEN an admin exports reports THEN the Admin_System SHALL generate downloadable Excel/PDF reports

### Requirement 12: 后台权限管理

**User Story:** As a 超级管理员, I want to 管理后台用户角色和权限, so that 我可以控制不同人员的系统访问范围。

#### Acceptance Criteria

1. WHEN a super admin creates a role THEN the Admin_System SHALL allow assigning specific permissions to the role
2. WHEN a super admin assigns role to admin user THEN the Admin_System SHALL apply all role permissions to that user
3. WHEN an admin user logs in THEN the Admin_System SHALL only display menu items matching their permissions
4. WHEN an admin attempts unauthorized action THEN the Admin_System SHALL deny access and log the attempt

### Requirement 13: 系统配置管理

**User Story:** As a 系统管理员, I want to 配置系统参数和AI服务设置, so that 我可以优化系统性能和AI解析效果。

#### Acceptance Criteria

1. WHEN an admin updates AI model settings THEN the System SHALL apply new settings to subsequent AI requests
2. WHEN configuration changes are saved THEN the System SHALL log the change with admin ID and timestamp

### Requirement 14: 数据隔离与安全

**User Story:** As a 用户, I want to 确保我的礼金数据只有我自己能看到, so that 我的隐私和财务信息得到保护。

#### Acceptance Criteria

1. WHEN a user queries gift records THEN the Gift_Record_System SHALL only return records where user_id matches the authenticated user
2. WHEN a user interacts with AI for queries THEN the AI_Parser SHALL only access and return data belonging to the authenticated user
3. WHEN a user attempts to access another user's data via API THEN the System SHALL deny access and return 403 Forbidden
4. WHEN database queries are executed THEN the Ledger_Service SHALL always include user_id filter in WHERE clause
5. WHEN AI generates responses THEN the AI_Parser SHALL never include data from other users in the context or output

### Requirement 15: 家庭数据共享

**User Story:** As a 用户, I want to 将我的礼金数据分享给家人, so that 家人可以查看和协助管理家庭人情账。

#### Acceptance Criteria

1. WHEN a user initiates sharing THEN the Share_Service SHALL generate a unique share invitation code valid for 24 hours
2. WHEN a family member accepts the invitation THEN the Share_Service SHALL create a share_relation record linking both users
3. WHEN a user has active share relations THEN the Gift_Record_System SHALL display a switcher to view shared data
4. WHEN viewing shared data THEN the Gift_Record_System SHALL clearly indicate the data owner and display records in read-only mode
5. WHEN a user revokes sharing THEN the Share_Service SHALL immediately remove the share_relation and revoke access
6. WHEN querying with AI on shared data THEN the AI_Parser SHALL respect the share permissions and only access authorized data
7. WHEN a sharer updates their records THEN the shared view SHALL reflect changes in real-time for family members

### Requirement 16: Docker部署

**User Story:** As a 运维人员, I want to 使用Docker一键部署整个系统, so that 我可以快速在服务器上搭建完整的运行环境。

#### Acceptance Criteria

1. WHEN running docker-compose up THEN the System SHALL start all services including backend, database, redis, and nginx
2. WHEN services start THEN the System SHALL automatically run database migrations and seed initial data
3. WHEN a service fails THEN Docker SHALL automatically restart the failed container up to 3 times
4. WHEN scaling is needed THEN the System SHALL support horizontal scaling of backend services via docker-compose scale
