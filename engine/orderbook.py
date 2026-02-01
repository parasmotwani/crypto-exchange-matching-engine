from sortedcontainers import SortedDict, SortedList
from .order import Side

class OrderBook:
    def __init__(self, symbol):
        self.symbol = symbol
        self.bids = SortedDict(lambda x: -x)  # highest price first
        self.asks = SortedDict()              # lowest price first

    def add_order(self, order):
        book = self.bids if order.side == Side.BUY else self.asks
        if order.price not in book:
            book[order.price] = SortedList(key=lambda o: o.timestamp)
        book[order.price].add(order)

    def remove_order(self, order):
        book = self.bids if order.side == Side.BUY else self.asks
        level = book.get(order.price)
        if level:
            level.discard(order)
            if not level:
                del book[order.price]

    def get_best_bid(self):
        if self.bids:
            price = next(iter(self.bids))
            qty = sum(o.remaining for o in self.bids[price])
            return price, qty
        return None, 0

    def get_best_ask(self):
        if self.asks:
            price = next(iter(self.asks))
            qty = sum(o.remaining for o in self.asks[price])
            return price, qty
        return None, 0
    
    def depth(self, side: Side, levels=10):
        """
        Return a list of [price, total_quantity] for top `levels` of bids or asks.
        """
        book = self.bids if side == Side.BUY else self.asks
        depth_list = []
        count = 0
        for price in book:
            orders = book[price]
            total_qty = sum(o.remaining for o in orders)
            depth_list.append([float(price), total_qty])
            count += 1
            if count >= levels:
                break
        return depth_list
