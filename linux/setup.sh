#!/bin/bash

# 脚本权限设置 (Linux)
# 为所有shell脚本添加执行权限

echo "========================================"
echo "设置脚本执行权限"
echo "========================================"
echo ""

# 获取脚本所在目录
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# 为所有.sh文件添加执行权限
echo "正在设置执行权限..."
chmod +x "$SCRIPT_DIR"/*.sh

echo ""
echo "已设置以下脚本的执行权限:"
ls -lh "$SCRIPT_DIR"/*.sh | awk '{print "  " $9 " (" $1 ")"}'

echo ""
echo "========================================"
echo "✅ 权限设置完成！"
echo "========================================"
echo ""
echo "现在可以直接运行脚本，例如:"
echo "  ./linux/git-init.sh"
echo "  ./linux/deploy.sh"
echo ""
