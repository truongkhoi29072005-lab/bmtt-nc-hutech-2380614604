"""Giao dien bam MD5 / SHA-256 / SHA-3-256 / BLAKE2b (Tkinter)."""
import hashlib
import importlib.util
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from md5_hash import md5

HERE = Path(__file__).resolve().parent


def _load(filename):
    spec = importlib.util.spec_from_file_location(
        filename.replace("-", "_").removesuffix(".py"), HERE / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


sha3 = _load("sha-3.py").sha3
blake2 = _load("blake2.py").blake2

ROWS = [
    ("MD5 (thuần Python)", lambda d: md5(d)),
    ("MD5 (hashlib)", lambda d: hashlib.md5(d).hexdigest()),
    ("SHA-256", lambda d: hashlib.sha256(d).hexdigest()),
    ("SHA-3-256", sha3),
    ("BLAKE2b (64 byte)", blake2),
]


class HashApp:
    def __init__(self, root):
        self.root = root
        root.title("Công cụ băm")
        root.geometry("760x520")
        self.file_data = None

        top = ttk.Frame(root, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="Chuỗi văn bản (UTF-8):").pack(anchor="w")
        self.input = tk.Text(top, height=5, wrap="word")
        self.input.pack(fill="x")
        self.input.bind("<<Modified>>", self._on_modified)

        btns = ttk.Frame(top)
        btns.pack(fill="x", pady=4)
        ttk.Button(btns, text="Băm tất cả", command=self.hash_all).pack(side="left")
        ttk.Button(btns, text="Chọn file...", command=self.pick_file).pack(
            side="left", padx=6)
        self.source = tk.StringVar(value="Nguồn: văn bản")
        ttk.Label(btns, textvariable=self.source).pack(side="left")

        self.outputs = []
        for name, _ in ROWS:
            frame = ttk.LabelFrame(self.root, text=name, padding=4)
            frame.pack(fill="x", padx=8, pady=2)
            var = tk.StringVar()
            info = tk.StringVar()
            ttk.Entry(frame, textvariable=var, state="readonly").pack(
                side="left", fill="x", expand=True)
            ttk.Label(frame, textvariable=info, width=16).pack(side="left", padx=4)
            ttk.Button(frame, text="Copy",
                       command=lambda v=var: self.copy(v)).pack(side="left")
            self.outputs.append((var, info))

        self.badge = tk.Label(root, text="", font=("Segoe UI", 11, "bold"),
                              padx=8, pady=4)
        self.badge.pack(pady=6)
        self.hash_all()

    def _on_modified(self, _event):
        if self.input.edit_modified():
            self.input.edit_modified(False)
            self.file_data = None
            self.source.set("Nguồn: văn bản")
            self.hash_all()

    def pick_file(self):
        path = filedialog.askopenfilename()
        if not path:
            return
        try:
            self.file_data = Path(path).read_bytes()
        except OSError as exc:
            messagebox.showerror("Lỗi", str(exc))
            return
        self.source.set(f"Nguồn: file {Path(path).name} ({len(self.file_data)} byte)")
        self.hash_all()

    def copy(self, var):
        self.root.clipboard_clear()
        self.root.clipboard_append(var.get())

    def hash_all(self):
        data = (self.file_data if self.file_data is not None
                else self.input.get("1.0", "end-1c").encode("utf-8"))
        results = []
        for (_, func), (var, info) in zip(ROWS, self.outputs):
            digest = func(data)
            var.set(digest)
            info.set(f"{len(digest) * 4} bit / {len(digest)} hex")
            results.append(digest)
        if results[0] == results[1]:
            self.badge.configure(text="MD5 thuần Python KHỚP hashlib",
                                 bg="#2e9e4f", fg="white")
        else:
            self.badge.configure(text="MD5 thuần Python KHÔNG khớp",
                                 bg="#c0392b", fg="white")


def main():
    root = tk.Tk()
    HashApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
