# Implementation Plan

## Phase 1: 项目初始化与基础架构

- [x] 1. 初始化项目结构
  - [x] 1.1 创建后端项目目录结构
    - 创建 `backend/` 目录，包含 `app/`, `tests/`, `alembic/` 子目录
    - 初始化 `pyproject.toml` 或 `requirements.txt`
    - 配置 FastAPI 应用入口 `main.py`
    - _Requirements: 14.1, 16.1_
  - [x] 1.2 创建小程序前端项目
    - 使用 uni-app 初始化微信小程序项目
    - 配置项目结构：`pages/`, `components/`, `api/`, `store/`
    - 配置 `manifest.json` 和 `pages.json`
    - _Requirements: 1.1_
  - [x] 1.3 创建后台管理前端项目
    - 使用 Vue3 + Element Plus 初始化项目
    - 配置项目结构：`views/`, `components/`, `api/`, `store/`, `router/`
    - _Requirements: 10.1, 11.1, 12.1_

- [x] 2. 配置数据库与ORM
  - [x] 2.1 配置PostgreSQL连接
    - 创建 `app/core/database.py` 配置数据库连接
    - 配置 SQLAlchemy 异步引擎
    - 创建数据库会话管理
    - _Requirements: 16.1_
  - [x] 2.2 创建数据库模型
    - 创建 `app/models/` 目录
    - 实现 User, Contact, LedgerRecord, ShareRelation 等模型
    - 配置模型关系和索引
    - _Requirements: 1.3, 2.4, 7.1, 15.2_
  - [x] 2.3 编写属性测试：JSON序列化往返
    - **Property 2: Natural Language Parsing Round-Trip**
    - **Validates: Requirements 2.6, 2.7**
  - [x] 2.4 配置Alembic数据库迁移
    - 初始化 Alembic 配置
    - 创建初始迁移脚本
    - _Requirements: 16.2_


## Phase 2: 用户认证模块

- [x] 3. 实现用户认证服务
  - [x] 3.1 实现微信OAuth登录
    - 创建 `app/services/auth_service.py`
    - 实现 code2session 接口调用
    - 实现用户创建/更新逻辑
    - _Requirements: 1.1, 1.2, 1.3, 1.4_
  - [x] 3.2 实现JWT Token管理
    - 创建 `app/core/security.py`
    - 实现 JWT 生成、验证、刷新逻辑
    - 配置 Token 过期时间
    - _Requirements: 1.4, 1.5_
  - [x] 3.3 编写属性测试：JWT Token有效性
    - **Property 1: JWT Token Validity**
    - **Validates: Requirements 1.4, 1.5**
  - [x] 3.4 实现认证中间件
    - 创建 `app/core/deps.py` 依赖注入
    - 实现当前用户获取逻辑
    - 实现权限验证装饰器
    - _Requirements: 14.1, 14.3_
  - [x] 3.5 创建用户API路由
    - 创建 `app/api/v1/auth.py`
    - 实现 `/auth/wechat-login`, `/auth/refresh`, `/users/me` 接口
    - _Requirements: 1.1, 1.2, 1.3, 1.4, 1.5_

- [x] 4. Checkpoint - 确保所有测试通过
  - Ensure all tests pass, ask the user if questions arise.

## Phase 3: 礼金记录核心模块

- [x] 5. 实现联系人服务
  - [x] 5.1 创建联系人CRUD服务
    - 创建 `app/services/contact_service.py`
    - 实现联系人创建、查询、更新、删除
    - 实现自动创建联系人逻辑
    - _Requirements: 7.1, 7.2, 7.3_
  - [x] 5.2 编写属性测试：联系人自动创建
    - **Property 11: Contact Auto-Creation**
    - **Validates: Requirements 7.1**
  - [x] 5.3 实现联系人合并功能
    - 实现合并重复联系人逻辑
    - 更新关联的礼金记录
    - _Requirements: 7.4_
  - [x] 5.4 编写属性测试：联系人合并完整性
    - **Property 13: Contact Merge Integrity**
    - **Validates: Requirements 7.4**
  - [x] 5.5 创建联系人API路由
    - 创建 `app/api/v1/contacts.py`
    - 实现联系人CRUD接口和合并接口
    - _Requirements: 7.1, 7.2, 7.3, 7.4_


- [x] 6. 实现礼金记录服务
  - [x] 6.1 创建礼金记录CRUD服务
    - 创建 `app/services/ledger_service.py`
    - 实现记录创建、查询、更新、删除
    - 实现数据隔离（user_id过滤）
    - _Requirements: 5.1, 5.2, 5.3, 5.5, 14.1, 14.4_
  - [x] 6.2 编写属性测试：记录创建完整性
    - **Property 5: Record Creation Integrity**
    - **Validates: Requirements 2.4**
  - [x] 6.3 编写属性测试：记录列表排序
    - **Property 7: Record List Ordering**
    - **Validates: Requirements 5.1**
  - [x] 6.4 编写属性测试：过滤器正确性
    - **Property 8: Filter Correctness**
    - **Validates: Requirements 5.2**
  - [x] 6.5 编写属性测试：编辑审计追踪
    - **Property 9: Edit Audit Trail**
    - **Validates: Requirements 5.3**
  - [x] 6.6 编写属性测试：删除完整性
    - **Property 10: Deletion Completeness**
    - **Validates: Requirements 5.5**
  - [x] 6.7 编写属性测试：数据隔离
    - **Property 16: Data Isolation Enforcement**
    - **Validates: Requirements 14.1, 14.2, 14.4, 14.5**
  - [x] 6.8 编写属性测试：跨用户访问拒绝
    - **Property 17: Cross-User Access Denial**
    - **Validates: Requirements 14.3**
  - [x] 6.9 创建礼金记录API路由
    - 创建 `app/api/v1/ledger.py`
    - 实现记录CRUD接口
    - _Requirements: 5.1, 5.2, 5.3, 5.4, 5.5_

- [x] 7. Checkpoint - 确保所有测试通过
  - Ensure all tests pass, ask the user if questions arise.

## Phase 4: AI能力集成

- [x] 8. 实现AI协调服务
  - [x] 8.1 配置KIMI LLM API
    - 创建 `app/services/ai/llm_service.py`
    - 配置API密钥和请求参数
    - 实现基础调用封装
    - _Requirements: 2.1, 6.1_
  - [x] 8.2 实现自然语言解析
    - 创建 `app/services/ai/parser_service.py`
    - 设计解析Prompt模板
    - 实现文本到结构化数据的转换
    - _Requirements: 2.1, 2.2, 2.3_
  - [x] 8.3 编写属性测试：AI解析必填字段
    - **Property 3: AI Parser Extracts Required Fields**
    - **Validates: Requirements 2.1**
  - [x] 8.4 编写属性测试：缺失字段检测
    - **Property 4: Missing Field Detection**
    - **Validates: Requirements 2.5**
  - [x] 8.5 实现智能查询功能
    - 创建查询意图识别逻辑
    - 实现查询结果自然语言生成
    - _Requirements: 6.1, 6.2, 6.3_
  - [x] 8.6 创建AI解析API路由
    - 创建 `app/api/v1/ai.py`
    - 实现 `/ledger/parse-text`, `/chat/query` 接口
    - _Requirements: 2.1, 6.1_


- [x] 9. 实现OCR服务
  - [x] 9.1 集成腾讯云OCR
    - 创建 `app/services/ai/ocr_service.py`
    - 配置腾讯云OCR SDK（tencentcloud-sdk-python-ocr）
    - 实现通用印刷体识别（GeneralBasicOCR）或表格识别（TableOCR）
    - 配置SecretId、SecretKey和Region
    - _Requirements: 3.1_
  - [x] 9.2 实现礼簿识别逻辑
    - 结合LLM对腾讯云OCR结果进行结构化
    - 实现批量记录生成
    - 处理OCR返回的TextDetections结果
    - _Requirements: 3.2_
  - [x] 9.3 创建OCR API路由
    - 实现 `/import/ocr` 接口
    - 实现批量确认导入接口
    - 处理腾讯云OCR的错误码和异常
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_

- [x] 10. Checkpoint - 确保所有测试通过
  - Ensure all tests pass, ask the user if questions arise.

## Phase 5: 导入导出与统计

- [x] 11. 实现导入导出服务
  - [x] 11.1 实现Excel导入
    - 创建 `app/services/import_service.py`
    - 实现Excel文件解析和验证
    - 实现批量导入逻辑
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_
  - [x] 11.2 编写属性测试：批量导入一致性
    - **Property 6: Batch Import Consistency**
    - **Validates: Requirements 3.4, 4.4**
  - [x] 11.3 实现数据导出
    - 创建 `app/services/export_service.py`
    - 实现Excel文件生成
    - 实现下载链接管理
    - _Requirements: 9.1, 9.2_
  - [x] 11.4 创建导入导出API路由
    - 创建 `app/api/v1/import_export.py`
    - 实现导入预览、确认、导出接口
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5, 9.1, 9.2_

- [x] 12. 实现统计服务
  - [x] 12.1 实现收支统计
    - 创建 `app/services/stats_service.py`
    - 实现总收入、总支出、净余额计算
    - 实现按时间段统计
    - _Requirements: 8.1_
  - [x] 12.2 编写属性测试：统计计算准确性
    - **Property 14: Stats Calculation Accuracy**
    - **Validates: Requirements 8.1, 8.2, 8.3**
  - [x] 12.3 实现月度趋势统计
    - 实现按月聚合收支数据
    - _Requirements: 8.2_
  - [x] 12.4 实现事件分布统计
    - 实现按事件类型聚合
    - _Requirements: 8.3_
  - [x] 12.5 实现Top联系人统计
    - 实现按交易金额排名
    - _Requirements: 8.4_
  - [x] 12.6 编写属性测试：Top联系人排名
    - **Property 15: Top Contacts Ranking**
    - **Validates: Requirements 8.4**
  - [x] 12.7 实现联系人余额计算
    - 实现单个联系人的收支净额
    - _Requirements: 7.2_
  - [x] 12.8 编写属性测试：联系人余额计算
    - **Property 12: Contact Balance Calculation**
    - **Validates: Requirements 7.2**
  - [x] 12.9 创建统计API路由
    - 创建 `app/api/v1/stats.py`
    - 实现统计相关接口
    - _Requirements: 8.1, 8.2, 8.3, 8.4_

- [x] 13. Checkpoint - 确保所有测试通过
  - Ensure all tests pass, ask the user if questions arise.


## Phase 6: 家庭共享模块

- [x] 14. 实现共享服务
  - [x] 14.1 实现邀请码生成
    - 创建 `app/services/share_service.py`
    - 实现唯一邀请码生成（24小时有效）
    - _Requirements: 15.1_
  - [x] 14.2 编写属性测试：邀请码过期
    - **Property 18: Share Invitation Expiration**
    - **Validates: Requirements 15.1, 15.2**
  - [x] 14.3 实现接受邀请逻辑
    - 验证邀请码有效性
    - 创建共享关系记录
    - _Requirements: 15.2_
  - [x] 14.4 实现共享数据访问
    - 实现查看被分享者数据（只读）
    - 实现权限验证
    - _Requirements: 15.3, 15.4_
  - [x] 14.5 编写属性测试：共享数据只读
    - **Property 19: Shared Data Read-Only**
    - **Validates: Requirements 15.4, 15.6**
  - [x] 14.6 实现撤销共享
    - 删除共享关系
    - 立即撤销访问权限
    - _Requirements: 15.5_
  - [x] 14.7 编写属性测试：撤销即时性
    - **Property 20: Share Revocation Immediacy**
    - **Validates: Requirements 15.5**
  - [x] 14.8 创建共享API路由
    - 创建 `app/api/v1/share.py`
    - 实现邀请、接受、撤销、查看共享数据接口
    - _Requirements: 15.1, 15.2, 15.3, 15.4, 15.5, 15.6, 15.7_

- [x] 15. Checkpoint - 确保所有测试通过
  - Ensure all tests pass, ask the user if questions arise.

## Phase 7: 后台管理系统

- [x] 16. 实现后台认证与权限





  - [x] 16.1 实现管理员认证


    - 创建 `app/services/admin_auth_service.py`
    - 实现用户名密码登录
    - 实现管理员JWT Token
    - _Requirements: 12.3_

  - [x] 16.2 实现RBAC权限系统

    - 创建角色和权限模型（已有Role, AdminUser模型）
    - 实现权限验证中间件
    - _Requirements: 12.1, 12.2, 12.3_
  - [ ]* 16.3 编写属性测试：管理员权限执行
    - **Property 21: Admin Permission Enforcement**
    - **Validates: Requirements 12.3, 12.4**
  - [x] 16.4 创建后台认证API


    - 创建 `app/api/admin/auth.py`
    - 实现登录、角色管理接口
    - _Requirements: 12.1, 12.2, 12.3, 12.4_

- [x] 17. 实现后台用户管理


  - [x] 17.1 实现用户列表与搜索




    - 创建 `app/services/admin_user_service.py`
    - 实现用户查询、搜索功能
    - _Requirements: 10.1, 10.2_
  - [x] 17.2 实现用户状态管理





    - 实现禁用/启用用户功能
    - _Requirements: 10.3, 10.4_
  - [x] 17.3 编写属性测试：用户状态执行






    - **Property 22: User Status Enforcement**
    - **Validates: Requirements 10.3, 10.4**
  - [x] 17.4 创建后台用户管理API


    - 创建 `app/api/admin/users.py`
    - 实现用户管理接口
    - _Requirements: 10.1, 10.2, 10.3, 10.4_


- [x] 18. 实现后台数据统计
  - [x] 18.1 实现运营数据统计

    - 创建 `app/services/admin_stats_service.py`
    - 实现DAU、MAU、新增用户、留存率计算
    - _Requirements: 11.1_
  - [x] 18.2 实现功能使用统计
    - 统计各功能模块使用情况
    - _Requirements: 11.2_
  - [x] 18.3 实现报表导出
    - 实现Excel/PDF报表生成
    - _Requirements: 11.3_
  - [x] 18.4 创建后台统计API
    - 创建 `app/api/admin/stats.py`
    - 实现统计和报表接口
    - _Requirements: 11.1, 11.2, 11.3_

- [x] 19. 实现系统配置管理

  - [x] 19.1 实现配置CRUD





    - 创建 `app/services/config_service.py`
    - 实现AI模型、OCR等配置管理
    - _Requirements: 13.1, 13.2, 13.3_
  - [x] 19.2 创建配置管理API





    - 创建 `app/api/admin/config.py`
    - 实现配置查询和更新接口
    - _Requirements: 13.1, 13.2, 13.3_

- [x] 20. Checkpoint - 确保所有测试通过



  - Ensure all tests pass, ask the user if questions arise.

## Phase 8: 小程序前端开发

- [x] 21. 实现小程序基础框架


  - [x] 21.1 配置全局样式与设计系统




    - 根据UI设计规范配置全局CSS变量（品牌色、功能语义色、中性灰阶）
    - 配置字体族、字号层级（H1-Caption）、字重
    - 配置间距系统（8pt基准）、圆角、阴影
    - 创建 `styles/variables.scss` 统一管理设计Token
    - _Requirements: UI设计规范_
  - [x] 21.2 实现公共组件库


    - 实现按钮组件（主按钮、次按钮、文本按钮，含Pressed/Disabled状态）
    - 实现输入框组件（通用输入框、自然语言大输入框，含Focus/Error状态）
    - 实现记录卡片组件（头像、姓名、事件Tag、日期、金额、收支标识）
    - 实现标签组件（事件类型、关系标签、待回礼/已回礼状态标签）
    - 实现空状态组件（插画 + 人情味文案）
    - 实现Loading组件（菊花 + "正在为你算清这笔人情账…"）
    - 实现Toast组件（成功/警告/错误，1.5-2秒自动消失）
    - 实现确认弹窗组件（左取消、右确认删除红色按钮）
    - _Requirements: UI设计规范_

  - [x] 21.3 配置API请求封装

    - 创建 `api/request.js` 封装uni.request
    - 配置请求拦截器（Token注入）
    - 配置响应拦截器（错误处理）
    - _Requirements: 1.4_
  - [x] 21.4 配置状态管理


    - 使用Pinia或Vuex配置全局状态
    - 管理用户信息、Token等
    - _Requirements: 1.4_


- [x] 22. 实现登录与首页


  - [x] 22.1 实现微信登录页面


    - 创建登录页面UI（品牌Logo、授权按钮）
    - 实现微信授权登录流程
    - _Requirements: 1.1, 1.2_


  - [x] 22.2 实现首页

    - 实现顶部欢迎语（时间段问候 + 用户昵称）
    - 实现主信息卡片（品牌渐变背景 + 白色数字：今年/本月收入/支出/净差）
    - 实现快速入口区域（大按钮「记一笔」+ 辅助入口：扫描礼簿/导入Excel/智能查询）
    - 实现最近记录列表（记录卡片组件）
    - 实现空数据状态（插画 + "先记下第一笔礼金吧"）
    - 实现下拉刷新（刷新统计 + 最新记录）

    - _Requirements: 8.1, 5.1, UI设计规范_
  - [x] 22.3 实现底部导航

    - 配置TabBar（首页、记录、统计、我的）
    - 配置图标（线性简约outline，线宽1.5px）
    - 配置选中/未选中状态颜色
    - _Requirements: UI设计规范_

- [x] 23. 实现记录管理页面


  - [x] 23.1 实现记录列表页


    - 实现记录卡片列表（头像、姓名、事件Tag、日期、金额）
    - 实现筛选功能（按姓名、事件类型、收/支、日期范围）
    - 实现搜索功能
    - 实现下拉刷新和上拉加载分页
    - _Requirements: 5.1, 5.2_

  - [x] 23.2 实现自然语言添加页

    - 实现大输入框（占位文案："用一句话描述：比如『昨天给张三结婚随了500元』"）
    - 实现语音输入按钮（≥44px点击区域）
    - 实现输入框状态（默认/聚焦/错误）
    - 实现AI解析结果确认卡片（顶部提示 + 字段表 + 底部按钮）
    - 实现缺失字段高亮提示（红色提示 + 自动聚焦）
    - 实现字段编辑和保存
    - _Requirements: 2.1, 2.2, 2.3, 2.4, 2.5_

  - [x] 23.3 实现记录详情页

    - 实现记录详情展示
    - 实现编辑功能（表单型输入：日期→姓名→事件类型→收/支→金额→备注）
    - 实现删除功能（确认弹窗）
    - _Requirements: 5.3, 5.4, 5.5_

- [ ] 24. 实现扫描与导入页面
  - [x] 24.1 实现礼簿扫描页




    - 实现拍照/选图区域（引导文案："建议一次拍一页，保证文字清晰"）
    - 实现「开始识别」按钮和Loading状态（步骤进度）
    - 实现识别结果页面（表格列表：姓名/金额/备注）
    - 实现每行可点击编辑
    - 实现顶部统计（识别成功条数 + 疑似有问题条数）
    - 实现底部按钮（"全选删除"、"确认导入"）
    - 实现识别失败退路（「重新拍一张」和「改用Excel导入」）
    - 实现口语化按钮文案："看起来没问题，导入这 XX 条记录"
    - _Requirements: 3.1, 3.2, 3.3, 3.4, 3.5_
  - [x] 24.2 实现Excel导入页




    - 实现文件选择上传
    - 实现预览列表（带验证状态）
    - 实现错误行高亮和错误信息展示
    - 实现确认导入和结果反馈
    - _Requirements: 4.1, 4.2, 4.3, 4.4, 4.5_


- [x] 25. 实现统计与查询页面



  - [x] 25.1 实现统计页


    - 实现收支总览卡片（总收入/总支出/净余额）
    - 实现月度趋势柱状图（X轴月份，Y轴金额，收入绿/支出红）
    - 实现事件分布饼图/环图（中度饱和颜色）
    - 实现Top往来对象横向条形图（前5名）
    - 图表外部圆角卡片包裹，金额标注整百/整千
    - _Requirements: 8.1, 8.2, 8.3, 8.4_
  - [x] 25.2 实现智能查询页


    - 实现查询输入框（提示语："你可以问：'我去年随出去多少礼金？'"）
    - 实现对话气泡样式结果展示
    - 实现"查看明细"按钮跳转过滤后记录列表
    - 实现追问功能（同一页面保持聊天上下文）
    - 实现无结果友好提示
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.5_

- [x] 26. 实现个人中心与共享



  - [x] 26.1 实现个人中心页


    - 实现用户信息展示（头像、昵称）
    - 实现数据功能（导出Excel、手动备份）
    - 实现个性化设置（显示单位：元/千元）
    - 实现安全相关（隐私说明、数据加密备份说明）
    - 实现安全感提示："已安全保存到云端，可随时在任意手机恢复。"
    - _Requirements: 9.1, 9.2, 9.3_
  - [x] 26.2 实现家庭共享页


    - 实现生成邀请码（显示有效期24小时）
    - 实现输入邀请码加入
    - 实现共享关系列表（显示分享者/被分享者）
    - 实现数据切换器（切换查看被分享数据）
    - 实现共享数据只读标识
    - 实现撤销共享功能
    - _Requirements: 15.1, 15.2, 15.3, 15.4, 15.5, 15.6, 15.7_
  - [x] 26.3 实现联系人管理页


    - 实现联系人列表（带关系标签）
    - 实现联系人详情（往来记录、净余额）
    - 实现联系人编辑（姓名、关系类型、电话、备注）
    - 实现联系人合并功能
    - _Requirements: 7.1, 7.2, 7.3, 7.4_

- [x] 27. Checkpoint - 确保所有测试通过



  - Ensure all tests pass, ask the user if questions arise.

## Phase 9: 后台管理前端开发

- [x] 28. 实现后台基础框架


  - [x] 28.1 配置路由和布局





    - 配置Vue Router路由
    - 实现左侧侧边栏 + 顶部导航 + 内容区卡片布局
    - 配置后台配色（Brand Red + Gray为主）
    - _Requirements: 12.3, UI设计规范_
  - [x] 28.2 实现登录页面


    - 实现管理员登录表单
    - 实现Token存储和路由守卫
    - _Requirements: 12.3_
  - [x] 28.3 配置API请求


    - 封装axios请求
    - 配置拦截器
    - _Requirements: 12.3_


- [x] 29. 实现后台功能页面





  - [x] 29.1 实现数据看板页


    - 实现核心指标卡片（DAU、MAU、新增用户、留存率）
    - 实现趋势图表（品牌红 + 功能色，统一Legend）
    - _Requirements: 11.1, 11.2_
  - [x] 29.2 实现用户管理页


    - 实现用户列表表格（行高40-48px，奇偶行浅色区分，悬停高亮）
    - 实现搜索和筛选（按昵称、openid、注册日期）
    - 实现禁用/启用操作
    - _Requirements: 10.1, 10.2, 10.3, 10.4_
  - [x] 29.3 实现权限管理页


    - 实现角色列表和编辑
    - 实现权限分配
    - _Requirements: 12.1, 12.2_
  - [x] 29.4 实现系统配置页


    - 实现配置表单
    - 实现AI模型配置（KIMI API）
    - 实现OCR配置（腾讯云OCR SecretId/SecretKey/Region）
    - _Requirements: 13.1, 13.2, 13.3_

- [x] 30. Checkpoint - 确保所有测试通过



  - Ensure all tests pass, ask the user if questions arise.

## Phase 10: Docker部署

- [x] 31. 配置Docker环境



  - [x] 31.1 创建后端Dockerfile


    - 配置Python环境
    - 安装依赖（包括tencentcloud-sdk-python-ocr）
    - 配置启动命令
    - _Requirements: 16.1_
  - [x] 31.2 创建前端Dockerfile


    - 配置Node环境构建
    - 配置Nginx静态服务
    - _Requirements: 16.1_
  - [x] 31.3 创建docker-compose.yml



    - 配置所有服务（backend, admin-frontend, postgres, redis, nginx）
    - 配置网络和卷
    - 配置环境变量
    - _Requirements: 16.1, 16.2_
  - [x] 31.4 配置Nginx反向代理


    - 创建nginx.conf
    - 配置API路由和静态文件服务
    - _Requirements: 16.1_
  - [x] 31.5 创建初始化脚本


    - 创建数据库初始化脚本
    - 创建管理员账号初始化
    - _Requirements: 16.2_
  - [x] 31.6 创建部署文档


    - 编写部署说明README
    - 编写环境变量配置说明
    - _Requirements: 16.1, 16.2, 16.3, 16.4_

- [x] 32. Final Checkpoint - 确保所有测试通过



  - Ensure all tests pass, ask the user if questions arise.
