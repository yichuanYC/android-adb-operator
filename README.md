# android-adb-operator

**用无线调试 ADB 操作 Android 手机——不启用无障碍（no a11y）、不装屏幕助手 App。**

读屏用 `screencap` + OCR 或 `uiautomator dump`，点击用 `input tap`。
可在 proot Ubuntu（如 Android 上的 DSH Go）或任何能跑 `adb` 的主机上使用。

> 现有方案要么注册 AccessibilityService（屏幕上有悬浮条/确认卡，可能被目标 App 检测），
> 要么装手机助手 App（同样依赖无障碍）。这里换一条链路：`无线 ADB → 读屏 → 坐标点击`，
> 不注册任何无障碍服务。

English: [README.en.md](README.en.md)

## 特性

- 无线调试自连：配对一次，换 WiFi / 热点后只需重新 connect
- 读屏三路：`screencap` + tesseract OCR / `uiautomator dump` / 直接读节点
- `FLAG_SECURE` 黑屏时的降级方案：临时开无障碍总开关 dump，完事立刻关回（不注册无障碍服务）
- 坐标永远取自最新 dump/截图，带前台校验
- 学习通考试场景 playbook（见 `docs/studyx-playbook.md`）

## 关键词

android, adb, wireless debugging, adb pair, adb connect, no accessibility, a11y-free,
accessibility-free, uiautomator dump, uiautomator without accessibility, screenshot OCR,
tesseract, input tap, input swipe, UI automation, phone automation, proot, DSH,
chaoxing, 学习通, exam playbook

## 快速开始

> 若仓库放在 `/sdcard` 这类没有执行位的分区，请用 `bash scripts/xxx.sh`、`python3 scripts/xxx.py` 调用（`./` 会 Permission denied）。

```bash
# 1. 手机：开发者选项 → 无线调试 → 使用配对码配对设备
#    记下 6 位配对码、IP 地址和端口（配对端口），以及页面上的连接端口
apt-get update && apt-get install -y android-tools-adb tesseract-ocr tesseract-ocr-chi-sim

# 2. 配对（只需一次）
scripts/adb_pair.sh 192.168.x.x <配对端口> <6位码> <连接端口>

# 3. 读屏
adb exec-out screencap -p > /tmp/s.png
scripts/ocr_find.py /tmp/s.png 我的课程

# 或（截图全黑 / FLAG_SECURE 时）
scripts/ui_dump.sh /sdcard/ui.xml
scripts/ui_find.py /sdcard/ui.xml 我的课程

# 4. 点击（用上一步输出的 x,y）
adb shell input tap <x> <y>
adb shell dumpsys window | grep mCurrentFocus
```

## 仓库结构

```
SKILL.md                        DSH skill 入口
README.md / README.en.md        说明（中/英）
llms.txt                        给 Agent 的速览
scripts/adb_pair.sh             配对 + 连接
scripts/adb_reconnect.sh        重连 / 自动读 tls_port
scripts/ui_dump.sh              临时开总开关 → dump → 关回
scripts/ui_find.py              按文字找节点 → 中心坐标
scripts/ocr_find.py             截图 OCR → 关键字坐标
docs/wireless-adb.md            配对、重连、端口、换网
docs/read-flows.md              读屏三条路的取舍与 FLAG_SECURE
docs/troubleshooting.md         常见失败排查
docs/studyx-playbook.md         学习通考试流程与红线
examples/prompt-template.md     直接发给 DSH 的提示词
examples/sample_ui.xml          离线示例 dump（冒烟测试用）
tests/smoke_test.sh             离线冒烟测试
.github/workflows/ci.yml        语法检查 CI
```

## 限制

- 依赖 Android 版本 / App 版本 / WebView 行为，随时可能失效
- `adb_enabled`、开发者选项、无线调试本身是可检测痕迹，本方法不承诺“免检”
- `FLAG_SECURE` 下截图不可用；dump 能看到什么取决于 App 的 WebView 可访问性
- 需要一次手工配对；换网后 IP/端口会变
- 不能替代人的判断：验证码、活体、系统设置等需人工处理

## 合规

本仓库只提供操作方法与脚本，不含题库、答案，也不承诺绕过平台风控。
使用者应遵守所在平台规则与当地法律，自行承担使用后果。

## License

MIT
