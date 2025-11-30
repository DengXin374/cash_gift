# 快速启动指南

## 系统状态 ✅

所有核心服务已配置并测试通过！

## 启动步骤

### 1. 验证配置（可选）

```bash
cd backend
python test_all_connections.py
```

预期输出：
```
🎉 所有测试通过！系统配置正确。
```

### 2. 运行数据库迁移

```bash
cd backend
alembic upgrade head
```

### 3. 启动开发服务器

```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

服务器将在 http://localhost:8000 启动

### 4. 访问 API 文档

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## 已配置的服务

| 服务 | 地址 | 状态 |
|------|------|------|
| PostgreSQL | 1.15.215.105:5432 | ✅ 已连接 |
| Redis | 1.15.215.105:6379 | ✅ 已连接 |
| 微信 API | api.weixin.qq.com | ✅ 已配置 |
| KIMI LLM | api.moonshot.cn | ✅ 已配置 |
| 腾讯云 OCR | - | ⚠️ 未配置（可选） |

## 运行测试

### 运行所有测试
```bash
cd backend
python -m pytest tests/ -v
```

### 运行属性测试
```bash
cd backend
python -m pytest tests/property/ -v
```

### 运行特定测试
```bash
cd backend
python -m pytest tests/property/test_jwt_token.py -v
```

## 开发工具

### 代码格式化
```bash
cd backend
black app/ tests/
```

### 代码检查
```bash
cd backend
ruff check app/ tests/
```

### 类型检查
```bash
cd backend
mypy app/
```

## API 端点示例

### 健康检查
```bash
curl http://localhost:8000/health
```

### 微信登录
```bash
curl -X POST http://localhost:8000/api/v1/auth/wechat-login \
  -H "Content-Type: application/json" \
  -d '{"code": "your-wechat-code"}'
```

### 获取当前用户
```bash
curl http://localhost:8000/api/v1/users/me \
  -H "Authorization: Bearer your-jwt-token"
```

### 创建礼金记录
```bash
curl -X POST http://localhost:8000/api/v1/ledger/records \
  -H "Authorization: Bearer your-jwt-token" \
  -H "Content-Type: application/json" \
  -d '{
    "contact_name": "张三",
    "direction": -1,
    "amount": 500,
    "event_type": "结婚",
    "event_date": "2025-01-15",
    "channel": "manual"
  }'
```

## 环境变量

所有配置在 `backend/.env` 文件中：

```env
# 数据库
DATABASE_URL=postgresql+asyncpg://app_user:***@1.15.215.105:5432/app_db

# Redis
REDIS_URL=redis://:***@1.15.215.105:6379/0

# JWT
SECRET_KEY=your-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# 微信小程序
WECHAT_APP_ID=wxf8476d88d1c239fa
WECHAT_APP_SECRET=***

# KIMI LLM API
KIMI_API_KEY=sk-***
KIMI_API_BASE_URL=https://api.moonshot.cn/v1

# 腾讯云 OCR（可选）
TENCENT_SECRET_ID=your-tencent-secret-id
TENCENT_SECRET_KEY=your-tencent-secret-key
TENCENT_REGION=ap-guangzhou
```

## 常见问题

### Q: 如何重置数据库？
```bash
cd backend
alembic downgrade base
alembic upgrade head
```

### Q: 如何清空 Redis 缓存？
```bash
redis-cli -h 1.15.215.105 -a your-password FLUSHDB
```

### Q: 如何查看日志？
开发模式下，日志会输出到控制台。

### Q: 如何配置腾讯云 OCR？
在 `.env` 文件中添加：
```env
TENCENT_SECRET_ID=your-actual-secret-id
TENCENT_SECRET_KEY=your-actual-secret-key
```

## 下一步

1. ✅ 系统配置完成
2. ✅ 所有测试通过
3. 🚀 开始实现 Phase 4: AI 能力集成
   - 实现 AI 协调服务
   - 实现自然语言解析
   - 实现智能查询功能
   - 实现 OCR 服务

## 技术支持

如有问题，请检查：
1. `CONNECTION_TEST_REPORT.md` - 连接测试报告
2. `REDIS_SETUP.md` - Redis 配置指南
3. 运行 `python test_all_connections.py` 诊断问题
