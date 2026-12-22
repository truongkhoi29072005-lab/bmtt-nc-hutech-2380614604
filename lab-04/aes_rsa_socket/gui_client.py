"""Client chat giao dien Tkinter (cung giao thuc AES + RSA voi server.py)."""
import socket
import threading
import tkinter as tk
from tkinter import messagebox, ttk

from client import connect, receive_messages
from protocol import DEFAULT_HOST, DEFAULT_PORT, encrypt_message, send_frame


class ChatApp:
    def __init__(self, root):
        self.root = root
        root.title("Chat AES + RSA")
        root.geometry("560x480")
        self.sock = None
        self.aes_key = None

        top = ttk.Frame(root, padding=8)
        top.pack(fill="x")
        ttk.Label(top, text="Host:").pack(side="left")
        self.host_var = tk.StringVar(value=DEFAULT_HOST)
        ttk.Entry(top, textvariable=self.host_var, width=16).pack(side="left", padx=4)
        ttk.Label(top, text="Port:").pack(side="left")
        self.port_var = tk.StringVar(value=str(DEFAULT_PORT))
        ttk.Entry(top, textvariable=self.port_var, width=7).pack(side="left", padx=4)
        self.connect_btn = ttk.Button(top, text="Kết nối", command=self.connect)
        self.connect_btn.pack(side="left", padx=4)
        self.disconnect_btn = ttk.Button(top, text="Ngắt kết nối",
                                         command=self.disconnect, state="disabled")
        self.disconnect_btn.pack(side="left")

        frame = ttk.Frame(root, padding=(8, 0))
        frame.pack(fill="both", expand=True)
        self.text = tk.Text(frame, state="disabled", wrap="word")
        scroll = ttk.Scrollbar(frame, command=self.text.yview)
        self.text.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.text.pack(side="left", fill="both", expand=True)

        bottom = ttk.Frame(root, padding=8)
        bottom.pack(fill="x")
        self.entry = ttk.Entry(bottom, state="disabled")
        self.entry.pack(side="left", fill="x", expand=True)
        self.entry.bind("<Return>", lambda _e: self.send())
        self.send_btn = ttk.Button(bottom, text="Gửi", command=self.send,
                                   state="disabled")
        self.send_btn.pack(side="left", padx=(6, 0))

        self.status = tk.StringVar(value="Chưa kết nối")
        ttk.Label(root, textvariable=self.status, relief="sunken",
                  anchor="w", padding=3).pack(fill="x")
        root.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---- tien ich giao dien (chi goi tren luong chinh) ----
    def append(self, line):
        self.text.configure(state="normal")
        self.text.insert("end", line + "\n")
        self.text.configure(state="disabled")
        self.text.see("end")

    def set_connected(self, connected):
        self.connect_btn.configure(state="disabled" if connected else "normal")
        self.disconnect_btn.configure(state="normal" if connected else "disabled")
        state = "normal" if connected else "disabled"
        self.entry.configure(state=state)
        self.send_btn.configure(state=state)
        self.status.set("Đã kết nối - mã hoá AES-CBC + RSA-2048" if connected
                        else "Chưa kết nối")

    # ---- hanh dong ----
    def connect(self):
        try:
            port = int(self.port_var.get())
        except ValueError:
            messagebox.showerror("Lỗi", "Port không hợp lệ")
            return
        host = self.host_var.get().strip() or DEFAULT_HOST
        self.connect_btn.configure(state="disabled")
        self.status.set("Đang kết nối và trao đổi khoá...")
        threading.Thread(target=self._connect_worker, args=(host, port),
                         daemon=True).start()

    def _connect_worker(self, host, port):
        try:
            sock, key = connect(host, port)
        except (OSError, ConnectionError, ValueError) as exc:
            self.root.after(0, self._connect_failed, str(exc))
            return
        self.root.after(0, self._connected, sock, key, host, port)

    def _connect_failed(self, reason):
        self.set_connected(False)
        self.append(f"* Kết nối thất bại: {reason}")

    def _connected(self, sock, key, host, port):
        self.sock, self.aes_key = sock, key
        self.set_connected(True)
        self.append(f"* Đã kết nối tới {host}:{port}")
        threading.Thread(
            target=self._receiver, args=(sock, key), daemon=True).start()

    def _receiver(self, sock, key):
        receive_messages(sock, key, lambda m: self._post(self.append, m))
        self._post(self._remote_closed, sock)

    def _post(self, func, *args):
        try:
            self.root.after(0, func, *args)
        except (RuntimeError, tk.TclError):
            pass  # cua so da dong

    def _remote_closed(self, sock):
        if sock is self.sock:
            self.append("* Kết nối đã đóng")
            self._cleanup()

    def send(self):
        message = self.entry.get()
        if not message or not self.sock:
            return
        try:
            send_frame(self.sock, encrypt_message(self.aes_key, message))
        except OSError:
            self.append("* Mất kết nối tới server")
            self._cleanup()
            return
        self.append(f"Bạn: {message}")
        self.entry.delete(0, "end")

    def _cleanup(self):
        sock, self.sock = self.sock, None
        if sock:
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            sock.close()
        self.set_connected(False)

    def disconnect(self):
        if self.sock:
            try:
                send_frame(self.sock, encrypt_message(self.aes_key, "exit"))
            except OSError:
                pass
            self.append("* Đã ngắt kết nối")
        self._cleanup()

    def on_close(self):
        self.disconnect()
        self.root.destroy()


def main():
    root = tk.Tk()
    ChatApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
