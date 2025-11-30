#!/bin/bash

# 数据备份脚本 (Linux)
# 用于备份数据库和重要文件

set -e

BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="backup_${TIMESTAMP}"

echo "========================================"
echo "数据备份脚本"
echo "========================================"
echo ""

# 创建备份目录
mkdir -p "$BACKUP_DIR"

echo "[1/4] 备份数据库..."
docker-compose exec -T postgres pg_dump -U postgres app_db > "$BACKUP_DIR/${BACKUP_NAME}_database.sql"
echo "✓ 数据库备份完成: ${BACKUP_NAME}_database.sql"

echo "[2/4] 备份环境变量..."
cp .env "$BACKUP_DIR/${BACKUP_NAME}_env.txt"
echo "✓ 环境变量备份完成: ${BACKUP_NAME}_env.txt"

echo "[3/4] 备份Docker配置..."
cp docker-compose.yml "$BACKUP_DIR/${BACKUP_NAME}_docker-compose.yml"
echo "✓ Docker配置备份完成: ${BACKUP_NAME}_docker-compose.yml"

echo "[4/4] 压缩备份文件..."
cd "$BACKUP_DIR"
tar -czf "${BACKUP_NAME}.tar.gz" \
    "${BACKUP_NAME}_database.sql" \
    "${BACKUP_NAME}_env.txt" \
    "${BACKUP_NAME}_docker-compose.yml"

# 删除临时文件
rm "${BACKUP_NAME}_database.sql" \
   "${BACKUP_NAME}_env.txt" \
   "${BACKUP_NAME}_docker-compose.yml"

cd ..

echo "✓ 备份压缩完成: ${BACKUP_NAME}.tar.gz"

# 显示备份大小
BACKUP_SIZE=$(du -h "$BACKUP_DIR/${BACKUP_NAME}.tar.gz" | cut -f1)

echo ""
echo "========================================"
echo "✅ 备份完成！"
echo "========================================"
echo ""
echo "备份文件: $BACKUP_DIR/${BACKUP_NAME}.tar.gz"
echo "文件大小: $BACKUP_SIZE"
echo ""
echo "恢复命令:"
echo "  tar -xzf $BACKUP_DIR/${BACKUP_NAME}.tar.gz -C $BACKUP_DIR"
echo ""

# 清理旧备份（保留最近7天）
echo "清理旧备份（保留最近7天）..."
find "$BACKUP_DIR" -name "backup_*.tar.gz" -mtime +7 -delete
echo "✓ 清理完成"
echo ""
