from fastapi import FastAPI, WebSocket, HTTPException
from pydantic import BaseModel, Field, field_validator
from enum import Enum
import datetime
import asyncio
import logging

from engine.order import Order
from engine.matching_engine import MatchingEngine
from engine.order import Side

# Logging setup
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI()
engine = MatchingEngine()

# Pydantic/Enum Definitions
class OrderTypeEnum(str, Enum):
    market = "market"
    limit = "limit"
    ioc = "ioc"
    fok = "fok"

class SideEnum(str, Enum):
    buy = "buy"
    sell = "sell"

class OrderRequest(BaseModel):
    symbol: str = Field(..., pattern=r"^[A-Z0-9\-]+$")
    order_type: OrderTypeEnum
    side: SideEnum
    quantity: float = Field(..., gt=0)
    price: float = Field(None, gt=0)

    @field_validator("price")
    @classmethod
    def price_required_for_limit(cls, v, info):
        # Use info.data to access other validated fields
        order_type = info.data.get("order_type")
        if order_type in {"limit", "ioc", "fok"} and v is None:
            raise ValueError("Price required for limit, ioc, fok orders")
        return v

# API Endpoints
@app.post("/order")
async def submit_order(order: OrderRequest):
    try:
        o = Order(
            symbol=order.symbol,
            order_type=order.order_type,
            side=order.side,
            quantity=order.quantity,
            price=order.price
        )
        trades = engine.submit_order(o)
        return {
            "order_id": o.order_id,
            "status": o.status,
            "trades": [t.__dict__ for t in trades]
        }
    except Exception as e:
        logger.error(f"Order submission failed: {e}")
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/orderbook/{symbol}")
async def get_orderbook(symbol: str):
    book = engine.get_book(symbol)
    return {
        "bids": [[float(price), sum(o.remaining for o in orders)] for price, orders in book.bids.items()],
        "asks": [[float(price), sum(o.remaining for o in orders)] for price, orders in book.asks.items()]
    }

@app.get("/bbo/{symbol}")
async def get_bbo(symbol: str):
    book = engine.get_book(symbol)
    bid_price, bid_qty = book.get_best_bid()
    ask_price, ask_qty = book.get_best_ask()
    return {
        "symbol": symbol,
        "best_bid": [bid_price, bid_qty],
        "best_ask": [ask_price, ask_qty]
    }

@app.websocket("/ws/marketdata/{symbol}")
async def ws_marketdata(websocket: WebSocket, symbol: str):
    await websocket.accept()
    try:
        while True:
            book = engine.get_book(symbol)
            bbo = {
                "timestamp": datetime.datetime.utcnow().isoformat() + "Z",
                "symbol": symbol,
                "asks": book.depth(Side.SELL),
                "bids": book.depth(Side.BUY),
            }
            await websocket.send_json(bbo)
            await asyncio.sleep(1)
    except Exception as e:
        logger.error(f"Marketdata WS error for {symbol}: {e}")
    finally:
        await websocket.close()

@app.websocket("/ws/trades/{symbol}")
async def ws_trades(websocket: WebSocket, symbol: str):
    await websocket.accept()
    last_seen = 0
    try:
        while True:
            trades = [t.__dict__ for t in engine.trades if t.symbol == symbol][last_seen:]
            for trade in trades:
                await websocket.send_json(trade)
            last_seen += len(trades)
            await asyncio.sleep(0.2)
    except Exception as e:
        logger.error(f"Trades WS error for {symbol}: {e}")
    finally:
        await websocket.close()