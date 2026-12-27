---
name: android-adb-operator
description: Android ADB operator without accessibility (no a11y). Control an Android phone via wireless debugging ADB from proot: pair/reconnect, screenshot+OCR, uiautomator dump with temporary accessibility toggle, coordinate tap, foreground checks. Also a DSH skill. 用无线调试 adb 操作 Android 手机，不启用无障碍/手机操控。
whenToUse: 用户要用 adb 直接操控 Android 手机 App，且明确不能或不想启用官方无障碍/手机操控时；或官方无障碍会遮挡屏幕、不可用时。Use when asked to control an Android phone via ADB without accessibility.
---

# Android ADB Operator (no accessibility)

用 proot Ubuntu 里的 adb 通过无线调试操作手机。**不使用** DSH「手机操控」/无障碍服务。

## 何时使用
- 用户要求通过 adb 操控 Android App，并明确不能启用官方无障碍。
- 官方无障碍的悬浮条/确认卡会遮挡被操作 App，或可能被 App 检测。
- 要跨 App 读屏 + 点击，但不想装手机助手/无障碍工具。

## 前置
- 手机已开开发者选项与「无线调试」，并已完成配对（见 `docs/wireless-adb.md`）。
- proot 已装 adb：`apt-get install -y android-tools-adb`；
  截图 OCR 需要：`apt-get install -y tesseract-ocr tesseract-ocr-chi-sim`。

## 执行顺序
1. 连接：`scripts/adb_reconnect.sh <IP> <PORT>` 或 `scripts/adb_pair.sh ...`；`adb devices -l` 应为 `device`。
2. 确认前台：`adb shell dumpsys window | grep mCurrentFocus`。
3. 读屏（三选一，见 `docs/read-flows.md`）：
   - a) `adb exec-out screencap -p > /tmp/s.png` 后 OCR：`scripts/ocr_find.py /tmp/s.png <关键字>`
   - b) 截图全黑（FLAG_SECURE）时用 dump：`scripts/ui_dump.sh /sdcard/ui.xml`，
       然后 `scripts/ui_find.py /sdcard/ui.xml <关键字>`
   - c) 少量文字可直接读 dump 的 `text` / `bounds`。
4. 点击：`adb shell input tap <x> <y>`；滑动 `adb shell input swipe x1 y1 x2 y2 300`。
5. 校验：再查前台 Activity，确认是否跳转；未跳转先看 dump，不连点。
6. 循环 3–5。

## 硬规则
- 坐标必须来自**最新**截图/dump；弹窗、广告位都会让布局位移。
- 不启用任何无障碍服务；`accessibility_enabled` 只临时开、dump 完立刻关回。
- 用户手动操作时立即停手让路；验证码、人脸、系统设置交用户。
- 不拉通知栏、不按 Home/Back、不切其他 App——除非用户明确要求。
- 看到「确认/提交/交卷」类按钮且用户未要求提交时，停手等待。

## 参考文档
- `README.md` / `README.en.md` — 仓库说明（中/英）
- `llms.txt` — 给 Agent 的速览（machine-readable summary）
- `docs/wireless-adb.md` — 配对、重连、端口变化
- `docs/read-flows.md` — 截图/OCR/dump 取舍与 FLAG_SECURE
- `docs/troubleshooting.md` — 常见报错
- `docs/studyx-playbook.md` — 学习通考试流程与红线
- `examples/prompt-template.md` — 直接投喂给 DSH 的提示词模板
