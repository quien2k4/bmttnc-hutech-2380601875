import asyncio
import tornado.websocket
import tornado.httpclient


class WebSocketClient:
    def __init__(self):
        self.connection = None
        self.url = "ws://127.0.0.1:8888/websocket/"

    async def start(self):
        while True:
            try:
                await self.connect_and_read()

            except (OSError, tornado.httpclient.HTTPClientError,
                    tornado.websocket.WebSocketError):
                print("Could not connect, retrying in 3 seconds...")

            finally:
                if self.connection is not None:
                    self.connection.close()
                    self.connection = None

            await asyncio.sleep(3)

    async def connect_and_read(self):
        print("Reading...")

        self.connection = await tornado.websocket.websocket_connect(
            self.url,
            ping_interval=10,
            ping_timeout=10
        )

        print("Connected to server.")

        while True:
            message = await self.connection.read_message()

            if message is None:
                print("Disconnected, reconnecting...")
                break

            self.on_message(message)

    def on_message(self, message):
        print(f"Received word from server: {message}")


async def main():
    client = WebSocketClient()
    await client.start()


if __name__ == "__main__":
    asyncio.run(main())