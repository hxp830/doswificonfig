# Home Assistant Server DOS Tool

This is a Python terminal program for managing a Home Assistant server running on Armbian.

Current features:

- Custom "Home Assistant" text logo
- Fixed Home Assistant port: `8123`
- Scan the local network for hosts with port `8123` open
- Choose a discovered Home Assistant host before SSH login
- Manual host entry as a fallback
- Chinese step-by-step login prompts
- Default username: `root`
- Default password: `123456`
- SSH login to the server
- Chinese menu after login
- One-click WiFi configuration using:

```bash
nmcli device wifi connect 'wifiname' password 'wifinamepass'
```

- One-click Home Assistant restart
- One-click IP address viewing

## Run

```bash
python app.py
```

## Build EXE

Install dependencies:

```bash
pip install -r requirements.txt
```

Build the executable:

```bash
build_exe.bat
```

Generated file:

```bash
dist\ha_server_dos.exe
```

## Current menu

- `1` 配置 WiFi
- `2` 重启 Home Assistant
- `3` 查看服务器 IP
- `4` 查看 Home Assistant 地址
- `5` 查看系统信息
- `0` Exit

## Notes

- You need SSH enabled on the Armbian server.
- The program scans the current local `/24` network for `8123` first.
- Home Assistant web access is fixed as `http://server-ip:8123`.
- This project is structured so more features can be added later.
