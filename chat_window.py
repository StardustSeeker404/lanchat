import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from datetime import datetime

import encoder
from lan_bus import LanBus


class ChatWindow:
    def __init__(self, username):
        self.username = username
        self.current_target = "all"
        self.peer_names = {}
        self.sessions = {}

        self.root = tk.Tk()
        self.root.title(f"教室聊天 - {self.username}")
        self.root.geometry("750x800")
        self.center()

        self.colors = {
            "primary": "#07c160",
            "bg": "#f0f0f0",
            "border": "#e0e0e0",
            "text": "#333333",
        }
        self.font = ("Microsoft YaHei", 10)
        self.font_bold = ("Microsoft YaHei", 10, "bold")
        self.font_title = ("Microsoft YaHei", 14, "bold")

        self.create_widgets()
        self.bus = LanBus(username, self.on_message, self.on_peer_update)
        self.username = self.bus.username
        self.root.title(f"教室聊天 - {self.username}")
        self.user_label.config(text=f"👤 {self.username}")
        self.refresh_sessions()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()

    def center(self):
        self.root.update_idletasks()
        w, h = 750, 800
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def create_widgets(self):
        main = ttk.Frame(self.root, padding=10)
        main.pack(fill=tk.BOTH, expand=True)

        title = tk.Frame(main, bg=self.colors["primary"], height=50)
        title.pack(fill=tk.X, pady=(0, 10))
        title.pack_propagate(False)
        tk.Label(title, text="教室聊天室", font=self.font_title,
                 fg="white", bg=self.colors["primary"]).pack(side=tk.LEFT, padx=20)
        self.user_label = tk.Label(title, text=f"👤 {self.username}", font=self.font,
                                   fg="white", bg=self.colors["primary"])
        self.user_label.pack(side=tk.RIGHT, padx=20)

        content = ttk.Frame(main)
        content.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(content, bg=self.colors["bg"], width=200)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left.pack_propagate(False)
        tk.Label(left, text="会话", font=self.font_bold,
                 bg=self.colors["primary"], fg="white", pady=10).pack(fill=tk.X)

        self.session_list = tk.Listbox(left, bg=self.colors["bg"], fg=self.colors["text"],
                                       font=self.font, borderwidth=0, highlightthickness=0,
                                       exportselection=False)
        self.session_list.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.session_list.bind("<<ListboxSelect>>", self.on_session_select)

        right = ttk.Frame(content)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.chat_title = tk.Label(right, text="群聊（所有人）", font=self.font_bold,
                                   bg=self.colors["bg"], anchor=tk.W, padx=10, pady=5)
        self.chat_title.pack(fill=tk.X)

        self.chat_text = scrolledtext.ScrolledText(right, wrap=tk.WORD, font=self.font,
                                                   height=20, bg="white", relief=tk.FLAT)
        self.chat_text.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.chat_text.config(state="disabled")

        ctrl = tk.Frame(right, bg=self.colors["bg"])
        ctrl.pack(fill=tk.X, pady=(0, 8))
        tk.Label(ctrl, text="加密:", font=self.font, bg=self.colors["bg"]).pack(side=tk.LEFT)
        self.encode_var = tk.StringVar(value="微信式加密")
        ttk.Combobox(ctrl, textvariable=self.encode_var, values=encoder.METHODS,
                     state="readonly", width=12, font=self.font).pack(side=tk.LEFT, padx=5)

        self.input_text = scrolledtext.ScrolledText(right, height=4, font=self.font,
                                                    wrap=tk.WORD, relief=tk.FLAT)
        self.input_text.pack(fill=tk.X, pady=5)

        btns = tk.Frame(right, bg=self.colors["bg"])
        btns.pack(fill=tk.X)
        tk.Button(btns, text="发送消息", font=self.font_bold, bg=self.colors["primary"],
                  fg="white", command=self.send_message, padx=25, pady=8).pack(side=tk.RIGHT)
        tk.Button(btns, text="清空聊天", font=self.font, bg=self.colors["border"],
                  command=self.clear_chat, padx=20, pady=8).pack(side=tk.RIGHT, padx=10)

        self.status_var = tk.StringVar(value="就绪")
        tk.Label(right, textvariable=self.status_var, bg=self.colors["border"],
                 fg=self.colors["text"], font=("Microsoft YaHei", 9),
                 anchor=tk.W, padx=10, pady=3).pack(fill=tk.X)

        self.input_text.bind("<Control-Return>", lambda e: self.send_message())

    def show_toast(self, text, kind="群聊"):
        toast = tk.Toplevel(self.root)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        w, h = 340, 90
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        toast.geometry(f"{w}x{h}+{sw - w - 20}+{sh - h - 60}")

        frame = tk.Frame(toast, bg="#333333", bd=1, relief=tk.SOLID)
        frame.pack(fill=tk.BOTH, expand=True)

        tk.Label(frame, text=f"新消息 · {kind}", font=("Microsoft YaHei", 11, "bold"),
                 fg="#07c160", bg="#333333").pack(anchor=tk.W, padx=14, pady=(10, 0))
        tk.Label(frame, text=text, font=("Microsoft YaHei", 10),
                 fg="white", bg="#333333", wraplength=w - 30, justify=tk.LEFT).pack(
            anchor=tk.W, padx=14, pady=(4, 10))

        toast.after(5000, toast.destroy)

    def refresh_sessions(self):
        if not hasattr(self, "bus"):
            return
        self.session_list.delete(0, tk.END)
        self.session_list.insert(tk.END, "🌍 群聊（所有人）")
        for pid, name in self.bus.online_peers():
            self.session_list.insert(tk.END, f"👤 {name}")
        if self.current_target == "all":
            self.session_list.selection_set(0)
        else:
            for i in range(self.session_list.size()):
                text = self.session_list.get(i)
                if text.startswith("👤 ") and self.peer_names.get(self.current_target) == text[2:]:
                    self.session_list.selection_set(i)
                    break

    def on_session_select(self, event):
        sel = self.session_list.curselection()
        if not sel:
            return
        text = self.session_list.get(sel[0])
        if text.startswith("🌍"):
            self.current_target = "all"
            self.chat_title.config(text="群聊（所有人）")
        else:
            name = text[2:]
            for pid, pname in self.bus.online_peers():
                if pname == name:
                    self.current_target = pid
                    self.peer_names[pid] = pname
                    self.chat_title.config(text=f"与 {name} 私聊")
                    break
        self.render_current_session()

    def append_to_session(self, session, text):
        if session not in self.sessions:
            self.sessions[session] = []
        self.sessions[session].append(text)
        if self.current_target == session:
            self.render_current_session()

    def render_current_session(self):
        key = self.current_target
        self.chat_text.config(state="normal")
        self.chat_text.delete("1.0", tk.END)
        for line in self.sessions.get(key, []):
            self.chat_text.insert(tk.END, line)
        self.chat_text.config(state="disabled")
        self.chat_text.see(tk.END)

    def on_message(self, sender_id, sender_name, content, timestamp, session):
        def update():
            key = "all" if session == "all" else sender_id
            text = f"[{timestamp}] {sender_name}:\n{content}\n\n"
            self.append_to_session(key, text)
            self.status_var.set(f"📩 收到来自 {sender_name} 的消息")
            preview = content if len(content) <= 20 else content[:20] + "..."
            kind = "群聊" if session == "all" else "私聊"
            self.show_toast(f"{sender_name}: {preview}", kind)
        self.root.after(0, update)

    def on_peer_update(self):
        def update():
            self.refresh_sessions()
        self.root.after(0, update)

    def send_message(self):
        content = self.input_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("提示", "请输入消息内容")
            return
        encode = self.encode_var.get()
        ts = datetime.now().strftime("%m-%d %H:%M")
        ok = self.bus.send_chat(self.current_target, content, encode)
        if not ok:
            messagebox.showwarning("提示", "对方已离线，发送失败")
            return
        key = self.current_target
        if key == "all":
            text = f"[{ts}] 我:\n{content}\n\n"
        else:
            name = self.peer_names.get(key, "?")
            text = f"[{ts}] 我 → {name}:\n{content}\n\n"
        self.append_to_session(key, text)
        self.input_text.delete("1.0", tk.END)
        self.status_var.set("✓ 已发送")

    def clear_chat(self):
        if messagebox.askyesno("确认", "清空当前会话聊天记录？"):
            self.sessions[self.current_target] = []
            self.render_current_session()

    def on_closing(self):
        if messagebox.askokcancel("退出", "确定退出？"):
            self.bus.close()
            self.root.destroy()