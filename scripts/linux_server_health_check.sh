#!/bin/bash
set -euo pipefail

DISK_THRESHOLD=80
LOG_DIR="/var/log/app"

echo "=== Server Health & Resource Audit ($(date -u)) ==="

# 1. Check Root Disk Usage
DISK_USAGE=$(df -h / | awk 'NR==2 {print $5}' | tr -d '%')
echo "Root Disk Usage: ${DISK_USAGE}%"
if [ "$DISK_USAGE" -ge "$DISK_THRESHOLD" ]; then
  echo "WARNING: Disk usage exceeded ${DISK_THRESHOLD}%. Archiving old logs..."
  find "$LOG_DIR" -type f -name "*.log" -mtime +7 -exec gzip {} \; 2>/dev/null || true
fi

# 2. Check Memory Utilization
free -m | awk 'NR==2{printf "Memory Usage: %s/%sMB (%.2f%%)\n", $3, $2, $3*100/$2}'

# 3. Verify Critical Services
for svc in docker nginx ssh; do
  if systemctl is-active --quiet "$svc"; then
    echo "Service [$svc]: RUNNING"
  else
    echo "Service [$svc]: INACTIVE"
  fi
done
