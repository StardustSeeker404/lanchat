import base64
import random

METHODS = ["微信式加密", "反转加密", "凯撒密码", "Base64混合", "无加密"]


def encode(text, method="微信式加密"):
    if method == "微信式加密":
        return _wechat_encode(text)
    if method == "反转加密":
        return text[::-1]
    if method == "凯撒密码":
        return _caesar(text, 3)
    if method == "Base64混合":
        return _b64_mix(text)
    return text


def decode(text, method="微信式加密"):
    if method == "微信式加密":
        return _wechat_decode(text)
    if method == "反转加密":
        return text[::-1]
    if method == "凯撒密码":
        return _caesar(text, -3)
    if method == "Base64混合":
        return _b64_unmix(text)
    return text


def _wechat_encode(text):
    encoded = base64.b64encode(text.encode()).decode()
    return "".join(chr(ord(c) + 1) for c in encoded)


def _wechat_decode(text):
    try:
        unshifted = "".join(chr(ord(c) - 1) for c in text)
        return base64.b64decode(unshifted).decode()
    except Exception:
        return text


def _caesar(text, shift):
    res = []
    for ch in text:
        if "a" <= ch <= "z":
            res.append(chr((ord(ch) - 97 + shift) % 26 + 97))
        elif "A" <= ch <= "Z":
            res.append(chr((ord(ch) - 65 + shift) % 26 + 65))
        else:
            res.append(ch)
    return "".join(res)


def _b64_mix(text):
    s = base64.b64encode(text[::-1].encode()).decode()
    out = []
    for i in range(0, len(s), 2):
        out.append(s[i:i + 2])
        if i + 2 < len(s):
            out.append(random.choice("@#$%"))
    return "".join(out)


def _b64_unmix(text):
    try:
        cleaned = "".join(c for c in text if c not in "@#$%")
        return base64.b64decode(cleaned).decode()[::-1]
    except Exception:
        return text