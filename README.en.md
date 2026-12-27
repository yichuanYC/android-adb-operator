# android-adb-operator

**Control an Android phone with wireless-debugging ADB — no accessibility (no a11y), no on-screen helper app.**

Read the screen with `screencap` + OCR or `uiautomator dump`; tap with `input tap`.
Works from a proot Ubuntu environment (e.g. DSH Go on Android) or any host that can run `adb`.

> Most existing tools either register an AccessibilityService (which shows an overlay bar / confirmation
> cards and can be detected by the target app) or ship a phone-assistant app (which also relies on
> accessibility). This project takes a different route: `wireless ADB → read → coordinate tap`,
> without registering any accessibility service.

## Features

- Wireless debugging self-connect: pair once; after switching Wi-Fi/hotspot only `adb connect` again
- Three ways to read the screen:
  - `screencap` + tesseract OCR
  - `uiautomator dump` (temporary accessibility master switch, switched back off immediately)
  - raw dump text/bounds
- `FLAG_SECURE` fallback: temporarily flip `accessibility_enabled`, dump, flip back — no service bound
- All coordinates come from the latest dump/screenshot; foreground check after every tap
- A playbook for the Chaoxing/学习通 exam flow (see `docs/studyx-playbook.md`)

## Quick start

> If the repo is on a noexec partition (e.g. `/sdcard`), call `bash scripts/xxx.sh` and `python3 scripts/xxx.py` instead of `./scripts/...`.

```bash
# 1. Phone: Developer options → Wireless debugging → Pair device with pairing code
#    Note the 6-digit code, the IP:pair-port, and the IP:connect-port on the Wireless debugging page.
apt-get update && apt-get install -y android-tools-adb tesseract-ocr tesseract-ocr-chi-sim

# 2. Pair (once)
scripts/adb_pair.sh 192.168.x.x <pair-port> <6-digit-code> <connect-port>

# 3. Read the screen
adb exec-out screencap -p > /tmp/s.png
scripts/ocr_find.py /tmp/s.png "keyword"

# Or (when the screenshot is black / FLAG_SECURE)
scripts/ui_dump.sh /sdcard/ui.xml
scripts/ui_find.py /sdcard/ui.xml "keyword"

# 4. Tap (use x,y from the previous step)
adb shell input tap <x> <y>
adb shell dumpsys window | grep mCurrentFocus
```

## Repository layout

```
SKILL.md                      DSH skill entry
scripts/adb_pair.sh           pair + connect
scripts/adb_reconnect.sh      reconnect / auto-read tls_port
scripts/ui_dump.sh            temp accessibility toggle → dump → toggle back
scripts/ui_find.py            find node by text → center coordinate
scripts/ocr_find.py           screenshot OCR → keyword coordinate
docs/wireless-adb.md          pairing, reconnect, ports, network changes
docs/read-flows.md            screen-reading choices and FLAG_SECURE
docs/troubleshooting.md       common failures
docs/studyx-playbook.md       Chaoxing exam flow and red lines
examples/prompt-template.md   prompt to paste into a DSH agent
examples/sample_ui.xml        sample dump for the offline smoke test
tests/smoke_test.sh           offline smoke test
llms.txt                      short machine-readable summary for agents
```

## Limitations

- Depends on Android version / app version / WebView behaviour; may break at any time
- `adb_enabled`, developer options and wireless debugging are themselves detectable traces;
  this is **not** an "undetectable" promise
- Screenshots are unavailable under `FLAG_SECURE`; what `uiautomator dump` exposes depends on
  the app's WebView accessibility
- One manual pairing is required; IP and port change when the network changes
- Does not replace human judgement: captcha, liveness, system settings still need a human

## Compliance

This repository contains operation methods and scripts only — no question banks and no answers,
and no claim to bypass platform risk control. Use it in accordance with the rules of the platform
you are on and local law; you bear the consequences.

## License

MIT

## 中文

见 [README.md](README.md)。
