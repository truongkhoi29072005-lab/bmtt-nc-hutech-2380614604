"""Tornado WebSocket server: moi 3 giay gui ngau nhien mot tu toi moi client."""
import asyncio
import random

import tornado.ioloop
import tornado.web
import tornado.websocket

WORDS = ["apple", "banana", "orange", "grape", "melon"]
PORT = 8888


class WebSocketServer(tornado.websocket.WebSocketHandler):
    clients = set()

    def open(self):
        WebSocketServer.clients.add(self)

    def on_close(self):
        WebSocketServer.clients.discard(self)

    def on_message(self, message):
        pass  # server chi phat du lieu

    def check_origin(self, origin):
        return True

    @classmethod
    def send_message(cls, message):
        for client in list(cls.clients):
            try:
                client.write_message(message)
            except tornado.websocket.WebSocketClosedError:
                cls.clients.discard(client)


def send_random_word():
    WebSocketServer.send_message(random.choice(WORDS))


def make_app():
    return tornado.web.Application(
        [(r"/websocket/", WebSocketServer)],
        websocket_ping_interval=10, websocket_ping_timeout=30)


async def serve():
    make_app().listen(PORT)
    tornado.ioloop.PeriodicCallback(send_random_word, 3000).start()
    print(f"WebSocket server chay tai ws://localhost:{PORT}/websocket/")
    await asyncio.Event().wait()


def main():
    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        print("\nDa dung server.")


if __name__ == "__main__":
    main()
