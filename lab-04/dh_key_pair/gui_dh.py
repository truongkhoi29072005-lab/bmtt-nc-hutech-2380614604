"""Giao dien minh hoa trao doi khoa Diffie-Hellman (Tkinter)."""
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from client import client_exchange, load_public_key
from server import (PUBLIC_KEY_FILE, compute_shared_secret,
                    generate_parameters, generate_server_keys, save_public_key)


class DHApp:
    def __init__(self, root):
        self.root = root
        root.title("Trao đổi khoá Diffie-Hellman")
        root.geometry("720x520")
        self.server_private = None
        self.server_public = None
        self.client_public = None
        self.client_private = None
        self.server_secret = None
        self.client_secret = None

        self.status = tk.StringVar(value="Sẵn sàng")
        self.progress = ttk.Progressbar(root, mode="indeterminate")

        box1 = ttk.LabelFrame(root, text="(a) Server", padding=8)
        box1.pack(fill="x", padx=8, pady=4)
        self.gen_btn = ttk.Button(box1, text="Tạo tham số & cặp khoá Server",
                                  command=self.generate_server)
        self.gen_btn.pack(side="left")
        ttk.Button(box1, text="Lưu server_public_key.pem",
                   command=self.save_server).pack(side="left", padx=6)
        ttk.Button(box1, text="Mở public key...",
                   command=self.open_server).pack(side="left")

        box2 = ttk.LabelFrame(root, text="(b) Client", padding=8)
        box2.pack(fill="x", padx=8, pady=4)
        ttk.Button(box2, text="Tạo cặp khoá Client từ public key Server",
                   command=self.generate_client).pack(side="left")

        box3 = ttk.LabelFrame(root, text="(c) Shared Secret", padding=8)
        box3.pack(fill="both", expand=True, padx=8, pady=4)
        ttk.Button(box3, text="Tính Shared Secret",
                   command=self.compute).pack(anchor="w")
        self.server_out = self._secret_row(box3, "Phía Server:")
        self.client_out = self._secret_row(box3, "Phía Client:")
        self.badge = tk.Label(box3, text="Chưa tính", bg="#cccccc",
                              font=("Segoe UI", 11, "bold"), padx=10, pady=4)
        self.badge.pack(pady=6)

        self.progress.pack(fill="x", padx=8)
        ttk.Label(root, textvariable=self.status, relief="sunken",
                  anchor="w", padding=3).pack(fill="x", padx=8, pady=4)

    def _secret_row(self, parent, label):
        ttk.Label(parent, text=label).pack(anchor="w", pady=(6, 0))
        row = ttk.Frame(parent)
        row.pack(fill="x")
        text = tk.Text(row, height=4, wrap="char")
        text.pack(side="left", fill="x", expand=True)
        ttk.Button(row, text="Copy hex",
                   command=lambda: self.copy(text)).pack(side="left", padx=6)
        return text

    def copy(self, text):
        value = text.get("1.0", "end").strip()
        if value:
            self.root.clipboard_clear()
            self.root.clipboard_append(value)
            self.status.set("Đã copy vào clipboard")

    @staticmethod
    def _set(text, value):
        text.delete("1.0", "end")
        text.insert("1.0", value)

    # (a)
    def generate_server(self):
        self.gen_btn.configure(state="disabled")
        self.progress.start(12)
        self.status.set("Đang tạo tham số...")
        threading.Thread(target=self._gen_worker, daemon=True).start()

    def _gen_worker(self):
        params = generate_parameters()
        result = generate_server_keys(params)
        try:
            self.root.after(0, self._gen_done, result)
        except (RuntimeError, tk.TclError):
            pass

    def _gen_done(self, result):
        _, self.server_private, self.server_public = result
        self.progress.stop()
        self.gen_btn.configure(state="normal")
        self.status.set("Đã tạo tham số DH 2048-bit và cặp khoá Server")

    def save_server(self):
        if not self.server_public:
            messagebox.showwarning("Thiếu khoá", "Hãy tạo khoá Server trước")
            return
        save_public_key(self.server_public)
        self.status.set(f"Đã lưu {PUBLIC_KEY_FILE.name}")

    def open_server(self):
        path = filedialog.askopenfilename(
            filetypes=[("PEM", "*.pem")], initialdir=PUBLIC_KEY_FILE.parent)
        if not path:
            return
        try:
            self.server_public = load_public_key(path)
        except (ValueError, OSError) as exc:
            messagebox.showerror("Lỗi", f"Không đọc được khoá: {exc}")
            return
        self.server_private = None  # chi co public key
        self.status.set("Đã mở public key Server (không có private key)")

    # (b)
    def generate_client(self):
        if not self.server_public:
            messagebox.showwarning("Thiếu khoá", "Cần public key Server")
            return
        self.client_private, self.client_public, self.client_secret = \
            client_exchange(self.server_public)
        self.status.set("Đã tạo cặp khoá Client")

    # (c)
    def compute(self):
        if not self.client_public:
            messagebox.showwarning("Thiếu khoá", "Hãy tạo khoá Client trước")
            return
        if not self.server_private:
            messagebox.showwarning(
                "Thiếu khoá", "Cần private key Server (tạo mới bằng nút (a))")
            return
        self.server_secret = compute_shared_secret(
            self.server_private, self.client_public)
        self._set(self.server_out, self.server_secret.hex())
        self._set(self.client_out, self.client_secret.hex())
        if self.server_secret == self.client_secret:
            self.badge.configure(text="KHỚP", bg="#2e9e4f", fg="white")
        else:
            self.badge.configure(text="KHÔNG KHỚP", bg="#c0392b", fg="white")


def main():
    root = tk.Tk()
    DHApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
