# LanChat

A simple LAN chat app for classrooms, built with Python, Tkinter and UDP.

## Features

- Group chat to everyone on the LAN
- Private chat with online users
- Online user list with heartbeat detection
- Multiple message encodings (WeChat-style, reverse, Caesar, Base64 mix, none)
- Duplicate names avoided with an IP suffix, e.g. `abc#51`
- Toast notification on new messages

## Requirements

- Python 3.6+
- Same LAN, UDP port `9999` allowed by firewall

## Run

```bash
python main.py
```

Enter a username and join the chat room.

## Build

```bash
pip install pyinstaller
pyinstaller -F -w --name LanChat main.py
```

The executable is generated at `dist/LanChat.exe`.

## Project layout

```
config.py        constants (port, heartbeat, timeout)
encoder.py       message encoding/decoding
lan_bus.py       UDP broadcast discovery, heartbeat, messaging
chat_window.py   chat UI, sessions, toasts
main.py          login window and entry point
```

## Notes

- Keep all devices on the same subnet.
- Windows Firewall may prompt on first run; allow UDP `9999`.
- Private chat works best across different devices.
- Tested with `Windows Sandbox` for standalone `.exe`.
