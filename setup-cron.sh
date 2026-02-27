#!/bin/bash
# 定时任务安装脚本
# 每天早上 7:00 自动生成 AI 日报

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
CRON_CMD="0 7 * * * cd $SCRIPT_DIR && ./run.sh >> $SCRIPT_DIR/logs/cron.log 2>&1"

echo "即将添加以下 cron 任务："
echo "$CRON_CMD"
echo ""

# 检查是否已存在
if crontab -l 2>/dev/null | grep -q "ai-daily-digest"; then
    echo "已存在 ai-daily-digest 定时任务，跳过"
else
    (crontab -l 2>/dev/null; echo "$CRON_CMD") | crontab -
    echo "定时任务已添加：每天 07:00 自动生成日报"
fi

echo "查看当前 cron: crontab -l"
echo "日报输出目录: $SCRIPT_DIR/output/"
echo "日志目录: $SCRIPT_DIR/logs/"
