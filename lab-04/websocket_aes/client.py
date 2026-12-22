"""Client WebSocket AES: nhap thong diep, in JSON ma hoa, giai ma doi chieu."""
import asyncio
import json
import sys

import tornado.websocket

from server import decrypt_response

URL = "ws://localhost:8889/websocket/aes/"


async def send_and_verify(conn, text):
    """Gui text, tra ve (response_dict, ban_giai_ma)."""
    await conn.write_message(json.dumps({"message": text}, ensure_ascii=False))
    reply = await conn.read_message()
    if reply is None:
        raise ConnectionError("Server da dong ket noi")
    data = json.loads(reply)
    return data, decrypt_response(data)


async def run(url=URL):
    loop = asyncio.get_running_loop()
    try:
        conn = await tornado.websocket.websocket_connect(url)
    except OSError as exc:
        print(f"Khong the ket noi toi {url}: {exc}")
        return
    print("Da ket noi toi server.")
    while True:
        try:
            text = await loop.run_in_executor(
                None, input, "Enter message ('exit' to quit): ")
        except (EOFError, KeyboardInterrupt):
            break
        if text.strip().lower() == "exit":
            break
        if not text:
            continue
        try:
            data, decrypted = await send_and_verify(conn, text)
        except (ConnectionError, tornado.websocket.WebSocketClosedError):
            print("Mat ket noi toi server.")
            break
        print(json.dumps(data, ensure_ascii=False, indent=2))
        status = "KHOP" if decrypted == text else "KHONG KHOP"
        print(f"Giai ma phia client: {decrypted!r} -> {status} ban goc")
    conn.close()


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nDa thoat.")


if __name__ == "__main__":
    main()
