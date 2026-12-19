import sys
import tkinter as tk
from tkinter import messagebox

from config import MAX_NAME_LEN
from chat_window import ChatWindow


class LoginWindow:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("教室聊天室")
        self.root.geometry("400x250")
        self.root.resizable(False, False)
        self.center()
        self.create_widgets()
        self.root.mainloop()

    def center(self):
        self.root.update_idletasks()
        w, h = 400, 250
        x = (self.root.winfo_screenwidth() - w) // 2
        y = (self.root.winfo_screenheight() - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    def create_widgets(self):
        f = tk.Frame(self.root, bg="#f0f0f0")
        f.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        tk.Label(f, text="教室聊天室", font=("Microsoft YaHei", 18, "bold"),
                 fg="#07c160", bg="#f0f0f0").pack(pady=(0, 20))

        tk.Label(f, text="请输入用户名:", font=("Microsoft YaHei", 11),
                 bg="#f0f0f0").pack(anchor=tk.W)

        self.name_var = tk.StringVar()
        entry = tk.Entry(f, textvariable=self.name_var, font=("Microsoft YaHei", 12), width=25)
        entry.pack(pady=5)
        entry.focus()

        tk.Button(f, text="进入聊天室", font=("Microsoft YaHei", 12, "bold"),
                  bg="#07c160", fg="white", command=self.login, width=15, pady=8).pack(pady=10)
        entry.bind("<Return>", lambda e: self.login())

    def login(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning("提示", "请输入用户名")
            return
        if len(name) > MAX_NAME_LEN:
            messagebox.showwarning("提示", f"用户名不能超过 {MAX_NAME_LEN} 个字符")
            return
        self.root.destroy()
        ChatWindow(name)


def main():
    if sys.version_info < (3, 6):
        print("需要 Python 3.6+")
        return
    try:
        LoginWindow()
    except Exception as e:
        messagebox.showerror("错误", f"启动失败: {e}")
        print(e)


if __name__ == "__main__":
    main()