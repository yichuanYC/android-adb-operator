# 发给 DSH 的提示词模板

把下面整段贴到另一台手机的 DSH 里（先确认那边的「手机操控」是关着的，并且已开开发者选项）：

```text
【任务说明】
在这台 Android 手机上用 proot Ubuntu 里的 adb（无线调试）来操作手机，不要开启 DSH 的
「手机操控」/无障碍。原因：官方无障碍会在屏幕上显示悬浮条和确认按钮，可能被 App 检测，
所以整条链路都不要碰无障碍。

一、连接（一次性配对，之后免配对）
1. 设置 → 关于手机 → 连点版本号 7 次开开发者选项；
   设置 → 系统/更多 → 开发者选项 → 打开「USB 调试」和「无线调试」。
2. 无线调试页 → 点「使用配对码配对设备」，弹出 6 位配对码 + IP 地址和端口（配对端口）；
   同一页还有「IP 地址和端口」（连接端口），两个端口不同。
3. 在 proot Ubuntu 里：
   apt-get update && apt-get install -y android-tools-adb
   adb pair <IP>:<配对端口> <6位配对码>
   adb connect <IP>:<连接端口>
   adb devices    # 显示 device 就通了
4. 换 WiFi/热点后 IP 和端口会变：重新 adb connect 即可，配对不用重做。
   端口可从「无线调试」页看，或连上后 `adb shell dumpsys adb | grep tls_port`。

二、读屏（不用无障碍）
- 先试截图：`adb exec-out screencap -p > /tmp/s.png`
- 如果截图全黑（App 开了 FLAG_SECURE），改用 uiautomator dump，临时开一下无障碍
  总开关让 WebView 暴露节点，dump 完立刻关回，绝不启用任何无障碍服务：
    adb shell settings put secure accessibility_enabled 1
    adb shell uiautomator dump /sdcard/ui.xml
    adb shell settings put secure accessibility_enabled 0
  然后解析 XML：取节点的 text 和 bounds，中心坐标就是点击点。
- 点击/滑动：`adb shell input tap <x> <y>`、`adb shell input swipe x1 y1 x2 y2 300`
- 坐标每次都要从最新的 dump/截图重新拿，不要写死（界面会因广告位/弹窗挪位置）。
- 不要拉通知栏、不要按 Home/Back、不要切任何 App；每步用
  `adb shell dumpsys window | grep mCurrentFocus` 核对前台是不是目标 App。

三、考试场景红线（如果我是在考试）
- 点下「开始考试」的那一刻起，学习通必须一直留在前台：不切回 DSH、不切别的 App、
  不按 Home/Back、不拉通知栏、不息屏。
- 我只做：截图、uiautomator dump、input tap/swipe。其它一概不做。
- 答题卡出现「交卷」按钮 → 立刻停手，交卷交给本人手动点，不要点交卷、不要点确认弹窗。
- 看到「考试 30 分钟内不允许提交」之类的提示 → 立刻停止提交尝试，绝不反复点击。
- 验证码、人脸/活体、系统设置页面 → 停手让本人操作；本人抢交互就停手等，不要重试。
- 每次点击后确认页面确实跳转；点偏/无反应先看当前焦点和 dump，不要连点。

四、其他
- 不要把 DSH 的「手机操控」打开（悬浮条会浮在被操作的 App 上层）。
- 这套方法需要 proot 里 adb 能连上无线调试；连不上的时候先检查：
  IP/端口是否变了、无线调试是否被系统关掉、配对是否丢了。
```

如果仓库已经拉到本机，也可以直接让 DSH 先读：

```text
请加载 dsh-adb-operator skill（SKILL.md），按 docs/wireless-adb.md 配好 adb，再按
docs/studyx-playbook.md 的流程操作。
```
