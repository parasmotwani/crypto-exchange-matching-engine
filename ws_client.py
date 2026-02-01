import asyncio
import websockets
import json
import time

async def listen_marketdata(symbol="BTC-USDT"):
    uri = f"ws://127.0.0.1:8000/ws/marketdata/{symbol}"
    backoff = 1
    while True:
        try:
            async with websockets.connect(uri, ping_interval=20, ping_timeout=10) as websocket:
                print(f"Connected to market data feed for {symbol}")
                backoff = 1  # Reset backoff after successful connect
                while True:
                    msg = await websocket.recv()
                    data = json.loads(msg)
                    print(f"Market Data Update: {data}")
        except (websockets.ConnectionClosed, ConnectionRefusedError) as e:
            print(f"Market data connection lost: {e}. Reconnecting in {backoff} seconds...")
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 30)  # exponential backoff max 30s
        except Exception as e:
            print(f"Unexpected error in market data listener: {e}")
            await asyncio.sleep(backoff)

async def listen_trades(symbol="BTC-USDT"):
    uri = f"ws://127.0.0.1:8000/ws/trades/{symbol}"
    backoff = 1
    while True:
        try:
            async with websockets.connect(uri, ping_interval=20, ping_timeout=10) as websocket:
                print(f"Connected to trades feed for {symbol}")
                backoff = 1
                while True:
                    msg = await websocket.recv()
                    trade = json.loads(msg)
                    print(f"New Trade: {trade}")
        except (websockets.ConnectionClosed, ConnectionRefusedError) as e:
            print(f"Trades connection lost: {e}. Reconnecting in {backoff} seconds...")
            await asyncio.sleep(backoff)
            backoff = min(backoff * 2, 30)
        except Exception as e:
            print(f"Unexpected error in trades listener: {e}")
            await asyncio.sleep(backoff)

async def main():
    await asyncio.gather(
        listen_marketdata(),
        listen_trades()
    )

if __name__ == "__main__":
    asyncio.run(main())
