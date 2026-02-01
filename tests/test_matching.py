import pytest
from engine.order import Order, OrderType, Side
from engine.matching_engine import MatchingEngine

def test_limit_order_full_match():
    engine = MatchingEngine()
    buy = Order("BTC-USDT", "limit", "buy", 1, 100)
    sell = Order("BTC-USDT", "limit", "sell", 1, 100)
    engine.submit_order(buy)
    trades = engine.submit_order(sell)
    assert len(trades) == 1
    trade = trades[0]
    assert trade.price == 100
    assert trade.quantity == 1
    assert trade.aggressor_side == "sell"
    assert buy.status == "filled"
    assert sell.status == "filled"

def test_partial_fill():
    engine = MatchingEngine()
    buy = Order("BTC-USDT", "limit", "buy", 2, 100)
    sell = Order("BTC-USDT", "limit", "sell", 1, 100)
    engine.submit_order(buy)
    trades = engine.submit_order(sell)
    assert len(trades) == 1
    assert buy.remaining == 1
    assert buy.status == "open"
    assert sell.status == "filled"

def test_fifo_behavior():
    engine = MatchingEngine()
    buy1 = Order("BTC-USDT", "limit", "buy", 1, 100)
    buy2 = Order("BTC-USDT", "limit", "buy", 1, 100)
    engine.submit_order(buy1)
    engine.submit_order(buy2)
    sell = Order("BTC-USDT", "limit", "sell", 2, 100)
    trades = engine.submit_order(sell)
    assert len(trades) == 2
    assert trades[0].maker_order_id == buy1.order_id
    assert trades[1].maker_order_id == buy2.order_id

def test_fok_cannot_fill():
    engine = MatchingEngine()
    buy = Order("BTC-USDT", "limit", "buy", 1, 100)
    fok_sell = Order("BTC-USDT", "fok", "sell", 2, 100)
    engine.submit_order(buy)
    trades = engine.submit_order(fok_sell)
    assert len(trades) == 0
    assert fok_sell.status == "cancelled"

def test_ioc_partial_fill():
    engine = MatchingEngine()
    buy = Order("BTC-USDT", "limit", "buy", 1, 100)
    ioc_sell = Order("BTC-USDT", "ioc", "sell", 2, 100)
    engine.submit_order(buy)
    trades = engine.submit_order(ioc_sell)
    assert len(trades) == 1
    assert ioc_sell.status == "partial"

def test_market_order():
    engine = MatchingEngine()
    buy = Order("BTC-USDT", "limit", "buy", 1, 100)
    engine.submit_order(buy)
    market_sell = Order("BTC-USDT", "market", "sell", 1)
    trades = engine.submit_order(market_sell)
    assert len(trades) == 1
    assert market_sell.status == "filled"
