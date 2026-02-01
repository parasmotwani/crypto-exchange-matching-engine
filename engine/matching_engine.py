from .order import OrderType, Side, Order
from .orderbook import OrderBook
import datetime
import uuid
import logging

logger = logging.getLogger(__name__)

class Trade:
    def __init__(self, symbol, price, quantity, maker_order, taker_order):
        self.trade_id = str(uuid.uuid4())
        self.timestamp = datetime.datetime.utcnow().isoformat() + "Z"
        self.symbol = symbol
        self.price = price
        self.quantity = quantity
        self.aggressor_side = taker_order.side.value
        self.maker_order_id = maker_order.order_id
        self.taker_order_id = taker_order.order_id

class MatchingEngine:
    def __init__(self):
        self.books = {}  # {symbol: OrderBook}
        self.trades = []

    def get_book(self, symbol):
        if symbol not in self.books:
            self.books[symbol] = OrderBook(symbol)
        return self.books[symbol]

    def submit_order(self, order: Order):
        logger.info(f"Received order: {order.__dict__}")

        def ensure_float(val):
            return float(val) if val is not None else val
        order.price = ensure_float(order.price)

        trades = []
        book = self.get_book(order.symbol)

        # Determine opposing book side and price matching function
        if order.side == Side.BUY:
            opp_book = book.asks
            match_price_cmp = lambda price: price <= (order.price if order.price is not None else float('inf'))
        else:
            opp_book = book.bids
            match_price_cmp = lambda price: price >= (order.price if order.price is not None else float('-inf'))

        # For FOK orders, checking if total quantity available to fill completely
        if order.order_type == OrderType.FOK:
            fillable_qty = 0
            for price, level_orders in opp_book.items():
                if not match_price_cmp(price):
                    break
                fillable_qty += sum(o.remaining for o in level_orders)
                if fillable_qty >= order.remaining:
                    break
            if fillable_qty < order.remaining:
                order.status = "cancelled"
                return trades

        # Matching loop
        while order.remaining > 0 and opp_book:
            best_price = next(iter(opp_book))
            if not match_price_cmp(best_price):
                break
            level_orders = opp_book[best_price]
            while order.remaining > 0 and level_orders:
                maker_order = level_orders[0]
                match_qty = min(order.remaining, maker_order.remaining)
                trade = Trade(order.symbol, best_price, match_qty, maker_order, order)
                self.trades.append(trade)
                trades.append(trade)
                order.remaining -= match_qty
                maker_order.remaining -= match_qty
                if maker_order.remaining == 0:
                    maker_order.status = "filled"
                    level_orders.pop(0)
                else:
                    maker_order.status = "open"
                if order.remaining == 0:
                    break
            if not level_orders:
                del opp_book[best_price]

        if order.remaining == 0:
            order.status = "filled"
        elif order.order_type == OrderType.IOC:
            order.status = "partial"
        elif order.order_type == OrderType.FOK:
            pass
        elif order.order_type == OrderType.LIMIT:
            if order.remaining > 0:
                book.add_order(order)
                order.status = "open"
        elif order.order_type == OrderType.MARKET:
            if order.remaining > 0:
                order.status = "partial"

        return trades
