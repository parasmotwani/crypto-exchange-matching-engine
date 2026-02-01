from enum import Enum
import uuid
import datetime

class OrderType(Enum):
    MARKET = "market"
    LIMIT = "limit"
    IOC = "ioc"
    FOK = "fok"

class Side(Enum):
    BUY = "buy"
    SELL = "sell"

class Order:
    def __init__(self, symbol, order_type, side, quantity, price=None):
        self.order_id = str(uuid.uuid4())
        self.symbol = symbol
        self.order_type = order_type if isinstance(order_type, OrderType) else OrderType(order_type)
        self.side = side if isinstance(side, Side) else Side(side)
        self.quantity = float(quantity)
        self.price = float(price) if price is not None else None
        self.timestamp = datetime.datetime.utcnow().timestamp()
        self.remaining = float(quantity)
        # Set initial status
        if self.order_type == OrderType.LIMIT:
            self.status = "open"
        else:
            self.status = "new"
