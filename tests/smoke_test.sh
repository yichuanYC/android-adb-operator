#!/usr/bin/env bash
# 离线冒烟测试：不需要连接设备，验证 ui_find.py 的坐标换算。
set -euo pipefail
cd "$(dirname "$0")/.."

out=$(python3 scripts/ui_find.py examples/sample_ui.xml 待办)
echo "$out"
[[ "$out" == 181,1556* ]] || { echo "ui_find text-match failed" >&2; exit 1; }

out2=$(python3 scripts/ui_find.py examples/sample_ui.xml 提交)
echo "$out2"
[[ "$out2" == 720,2982* ]] || { echo "ui_find desc-match failed" >&2; exit 1; }

echo "smoke test ok"
