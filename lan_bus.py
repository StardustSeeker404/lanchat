import socket
import threading
import time
import json
import uuid
from datetime import datetime

from config import PORT, BROADCAST_ADDR, HEARTBEAT_INTERVAL, ONLINE_TIMEOUT
import encoder


class LanBus:
    def __init__(self, username, on_message, on_peer_update):
        self.username = self._make_name(username)
        self.id = str(uuid.uuid4())
        self.start_time = time.time()
        self.on_message = on_message
        self.on_peer_update = on_peer_update
        self.peers = {}
        self.running = True

        self.seen_ids = set()
        self.seen_order = []
        self.max_seen = 500

        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        self.sock.bind(("0.0.0.0", PORT))
        self.sock.settimeout(1.0)

        threading.Thread(target=self._recv_loop, daemon=True).start()
        self._broadcast({"type": "HELLO", "id": self.id,
                         "name": self.username, "start": self.start_time})
        threading.Thread(target=self._heartbeat_loop, daemon=True).start()

    def _make_name(self, base):
        ip = "0.0.0.0"
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
        except Exception:
            pass
        suffix = ip.split(".")[-1]
        return f"{base}#{suffix}"

    def _send(self, addr, obj):
        try:
            data = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self.sock.sendto(data, addr)
        except Exception as e:
            print("send error", e)

    def _broadcast(self, obj):
        self._send((BROADCAST_ADDR, PORT), obj)

    def _remember_id(self, mid):
        if not mid:
            return
        self.seen_ids.add(mid)
        self.seen_order.append(mid)
        if len(self.seen_order) > self.max_seen:
            old = self.seen_order.pop(0)
            self.seen_ids.discard(old)

    def send_chat(self, target_id, content, encode_type):
        if target_id != "all" and target_id not in self.peers:
            return False
        encoded = encoder.encode(content, encode_type)
        mid = str(uuid.uuid4())
        packet = {
            "type": "MSG",
            "id": mid,
            "sender_id": self.id,
            "sender_name": self.username,
            "target_id": target_id,
            "content": encoded,
            "encode": encode_type,
            "timestamp": datetime.now().strftime("%m-%d %H:%M"),
        }
        if target_id == "all":
            self._broadcast(packet)
        else:
            ip = self.peers[target_id]["ip"]
            self._send((ip, PORT), packet)
        return True

    def _recv_loop(self):
        while self.running:
            try:
                data, addr = self.sock.recvfrom(65535)
                obj = json.loads(data.decode("utf-8"))
                t = obj.get("type")

                if t == "HELLO":
                    pid = obj.get("id")
                    name = obj.get("name")
                    if pid and pid != self.id:
                        self.peers[pid] = {"name": name, "last": time.time(), "ip": addr[0]}
                        self.on_peer_update()

                elif t == "BYE":
                    pid = obj.get("id")
                    if pid in self.peers:
                        self.peers.pop(pid, None)
                        self.on_peer_update()

                elif t == "MSG":
                    mid = obj.get("id")
                    if mid and mid in self.seen_ids:
                        continue
                    if mid:
                        self._remember_id(mid)

                    sender_id = obj.get("sender_id")
                    target_id = obj.get("target_id")
                    if sender_id == self.id:
                        continue
                    if target_id == self.id or target_id == "all":
                        content = encoder.decode(obj.get("content", ""), obj.get("encode", "无加密"))
                        session = "all" if target_id == "all" else sender_id
                        self.on_message(sender_id, obj.get("sender_name", "?"),
                                        content, obj.get("timestamp", ""), session)

                    if sender_id and sender_id != self.id:
                        old = self.peers.get(sender_id, {})
                        self.peers[sender_id] = {
                            "name": obj.get("sender_name", old.get("name", "?")),
                            "last": time.time(),
                            "ip": addr[0],
                        }

            except socket.timeout:
                pass
            except Exception as e:
                print("recv error", e)

    def _heartbeat_loop(self):
        while self.running:
            self._broadcast({"type": "HELLO", "id": self.id,
                             "name": self.username, "start": self.start_time})
            now = time.time()
            changed = False
            for pid in list(self.peers.keys()):
                if now - self.peers[pid]["last"] > ONLINE_TIMEOUT:
                    self.peers.pop(pid, None)
                    changed = True
            if changed:
                self.on_peer_update()
            time.sleep(HEARTBEAT_INTERVAL)

    def online_peers(self):
        items = [(pid, p["name"]) for pid, p in self.peers.items()]
        items.sort(key=lambda x: x[1])
        return items

    def close(self):
        self.running = False
        try:
            self._broadcast({"type": "BYE", "id": self.id})
        except Exception:
            pass
        try:
            self.sock.close()
        except Exception:
            pass