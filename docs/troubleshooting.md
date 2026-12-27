# 常见问题

## uiautomator dump: Aborted
报错 `Check failed: !location.empty() BOOTCLASSPATH and DEX2OATBOOTCLASSPATH must not be empty`
= shell 环境丢了 `BOOTCLASSPATH`。
- 用 proot 的 adb 直接 `adb shell uiautomator dump ...` 通常没问题（环境完整）。
- 若走其它 shell 通道，需先在该 shell 里带上正常的 `BOOTCLASSPATH`（`echo $BOOTCLASSPATH` 可看）。
- 另外确认 dump 输出确实写入：`ls -l /sdcard/ui.xml` 看时间戳，避免读到旧文件。

## dump 只有 WebView 容器，没有文字
无障碍没开。用 `scripts/ui_dump.sh` 的临时总开关方式。
（该脚本只临时改 `accessibility_enabled` 总开关，不启用无障碍服务，dump 完立即关回。）

## 截图全黑，只剩状态栏 / 系统浮层
App 设置了 FLAG_SECURE。改用 `uiautomator dump`（见 `read-flows.md`）。

## `input tap` 报 IllegalArgumentException: Error: Invalid arguments
坐标变量为空（OCR/查找没命中）。检查上一步输出，不要传空坐标。

## 点完没反应
先 `adb shell dumpsys window | grep mCurrentFocus` 看前台，再看最新 dump。
常见原因：坐标过期（布局变了）、页面未加载完、被弹窗遮挡。
不要连点，先确认状态。

## 换 WiFi 后 `adb devices` 为空
IP/端口变了：
- 从「无线调试」页读新 IP:端口 → `adb connect 新IP:新端口`
- 配过一次不需要重新配对

## 通知栏被误拉下来
`adb shell input keyevent 4` 关闭；尽量别点最底部 / 状态栏边缘。

## 弹窗按钮点不动 / 误关弹窗
- 弹窗文字可能被合并在一个节点里（例如 "确定取消"），坐标要按文字所在区域估算，
  或先点提示文字验证弹窗是否会被误关。
- 不确定时先停手，不要盲点；对「提交/交卷」类按钮尤其不要反复尝试。

## 误点「交卷」或确认框
出现在考试场景时：立即停手，不要反复点击；交由真人处理。

## Permission denied（`./scripts/xxx.sh` 跑不起来）
`/sdcard` 等 FUSE 分区不支持可执行位。改用：
`bash scripts/xxx.sh`、`python3 scripts/xxx.py`；或把仓库复制到 `/root/workspace` 再 `chmod +x`。

## ui_dump.sh 如何判断 dump 成功
- 脚本检查 `uiautomator dump` 输出里包含 `dumped to`，并在 dump 前删除旧文件，
  避免失败时读到上一次的结果。
- 脚本会记住原来的 `accessibility_enabled` 值，结束（含异常退出）时恢复，
  不会把你原本开着的无障碍总开关关掉。
