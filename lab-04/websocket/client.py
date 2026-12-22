"""Tornado WebSocket client: nhan tu tu server, tu ket noi lai sau 3 giay."""
import asyncio

import tornado.httpclient
import tornado.websocket

URL = "ws://localhost:8888/websocket/"
RECONNECT_DELAY = 3


def on_message(message):
    if message is not None:
        print(f"Received word from server: {message}")


async def run(url=URL, stop_event=None):
    while not (stop_event and stop_event.is_set()):
        closed = asyncio.get_running_loop().create_future()

        def callback(message):
            if message is None:
                if not closed.done():
                    closed.set_result(None)
            else:
                on_message(message)

        try:
            conn = await tornado.websocket.websocket_connect(
                url, on_message_callback=callback)
        except (OSError, tornado.websocket.WebSocketError,
                tornado.httpclient.HTTPError) as exc:
            print(f"Ket noi that bai ({exc}); thu lai sau {RECONNECT_DELAY}s")
            await asyncio.sleep(RECONNECT_DELAY)
            continue
        print("Da ket noi toi server.")
        await closed
        conn.close()
        print(f"Mat ket noi; thu lai sau {RECONNECT_DELAY}s")
        await asyncio.sleep(RECONNECT_DELAY)


def main():
    try:
        asyncio.run(run())
    except KeyboardInterrupt:
        print("\nDa thoat.")


if __name__ == "__main__":
    main()
