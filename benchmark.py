import time
from engine.order import Order
from engine.matching_engine import MatchingEngine



def benchmark_matching(num_orders=10000):
    engine = MatchingEngine()
    start = time.time()

    total_orders = num_orders
    buy_orders = num_orders // 2
    sell_orders = num_orders // 2

    assert buy_orders + sell_orders == total_orders

    start = time.time()
    for i in range(buy_orders):
        engine.submit_order(Order("BTC-USDT", "limit", "buy", 1, 100 + (i % 10)))
    for i in range(sell_orders):
        engine.submit_order(Order("BTC-USDT", "limit", "sell", 1, 100 + (i % 10)))
    end = time.time()

    elapsed = end - start
    print(f"Processed {total_orders} orders in {elapsed:.4f} seconds "
        f"({total_orders/elapsed:.2f} orders/sec)")

    # Place half buys, half sells at crossing prices
    for i in range(num_orders // 2):
        engine.submit_order(Order("BTC-USDT", "limit", "buy", 1, 100 + (i % 10)))
    for i in range(num_orders // 2):
        engine.submit_order(Order("BTC-USDT", "limit", "sell", 1, 100 + (i % 10)))
    end = time.time()
    print(f"{num_orders} orders processed in {end - start:.4f} seconds")
    print(f"Throughput: {num_orders/(end - start):.2f} orders/sec")

if __name__ == "__main__":
    benchmark_matching(10000)
