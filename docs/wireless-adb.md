# 无线调试 adb：配对与重连

## 一次性准备
1. 设置 → 关于手机 → 连点版本号 7 次，开启开发者选项。
2. 设置 → 系统 → 开发者选项 → 打开「USB 调试」和「无线调试」（Android 11+）。
3. 手机与控制端需能互通；本方案里控制端（proot Ubuntu）与手机同机，走本机回环。

## 配对（只需一次）
设置 → 开发者选项 → 无线调试 → **使用配对码配对设备**，记下：
- 6 位配对码
- 该弹窗里的「IP 地址和端口」= **配对端口**

> 注意：连接用的端口是「无线调试」页面上那一行「IP 地址和端口」，与配对端口不同。

```bash
apt-get install -y android-tools-adb

adb pair 192.168.x.x:<配对端口> <6位码>
adb connect 192.168.x.x:<连接端口>
adb devices -l        # 出现 device 即成功

# 或者用脚本
scripts/adb_pair.sh 192.168.x.x <配对端口> <6位码> <连接端口>
```

## 换 WiFi / 热点 / 重启后
- 配对密钥保存在设备端（`/data/misc/adb/adb_keys`），**不需要重新配对**。
- IP 与连接端口通常会变：
  - 设置页「无线调试」里的「IP 地址和端口」就是当前值；
  - 已连上时可 `adb shell dumpsys adb | grep tls_port` 复查。
- 重连：`adb connect <新IP>:<新端口>`，或 `scripts/adb_reconnect.sh <IP> <PORT>`。
- 部分机型断 WiFi 后会自动关掉「无线调试」，需要重新打开（可能提示“允许在此网络调试”）。
- `adb mdns services` 在部分机型无广播，不要依赖自动发现。

## 常见细节
- 连手机自己开的热点也能连：控制端与手机同机时，是回环到自身 wlan 地址。
- adb server 挂掉：`adb kill-server && adb start-server`。
- `service.adb.tcp.port` 不一定是无线调试端口，以 `dumpsys adb` 的 `tls_port` 或设置页为准。
