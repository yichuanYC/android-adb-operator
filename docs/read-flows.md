# 读屏：三条路与取舍

## 1. 截图 + OCR（首选，非 FLAG_SECURE 页面）
```bash
adb exec-out screencap -p > /tmp/s.png
scripts/ocr_find.py /tmp/s.png 关键字
```
- 输出关键字所在文字块的中心坐标（设备像素，`input tap` 直接可用）。
- 依赖 tesseract（chi_sim）。
- 适合纯文字界面；花体字、暗色遮罩下的彩色文字容易漏识别。
- 输出坐标来自截图像素，与 `input tap` 同一套坐标系（前提：截图分辨率 = 屏幕分辨率）。

## 2. uiautomator dump（FLAG_SECURE 黑屏时）
截图全黑（通常只剩状态栏/系统浮层）说明 App 设了 FLAG_SECURE。此时改用节点树：

```bash
scripts/ui_dump.sh /sdcard/ui.xml        # 临时开无障碍总开关 → dump → 立刻关回
scripts/ui_find.py /sdcard/ui.xml 关键字
```

`ui_dump.sh` 会把 `accessibility_enabled` 恢复成调用前的值（默认 0），
并在 dump 前删旧文件、校验输出含 `dumped to`，避免把旧结果当成新结果。

关键点：
- WebView 内容只有在无障碍总开关打开时才暴露；否则 dump 里只有 WebView 容器。
- 只临时 `adb shell settings put secure accessibility_enabled 1`，
  **不要启用任何无障碍服务**（包括 DSH 手机操控）。
- dump 完立刻 `settings put secure accessibility_enabled 0`。

## 3. 直接读 dump 的 text/bounds
页面简单时不用脚本，直接看 text 和 bounds 自己算中心点。

## 坐标与点击
- 坐标永远来自**最新**一次 dump/截图，不要缓存（弹窗、广告位会移动布局）。
- 点击：`adb shell input tap x y`
- 滑动：`adb shell input swipe x1 y1 x2 y2 300`
- 点完核对前台：`adb shell dumpsys window | grep mCurrentFocus`
- 不要连点：先看新状态再决定。

## 关于 checked
H5 选项节点的 `checked` 可能恒为 false，不能凭它判断是否选中；
用“页面是否跳到下一题/下一屏”来确认操作生效。
