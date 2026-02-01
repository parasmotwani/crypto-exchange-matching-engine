import pytest
from fastapi.testclient import TestClient

from api.main import app

client = TestClient(app)

def test_submit_limit_order_and_bbo():
    # Submit a buy order
    response = client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "limit",
        "side": "buy",
        "quantity": 1,
        "price": 100
    })
    assert response.status_code == 200
    buy_result = response.json()
    assert buy_result["status"] == "open"
    assert buy_result["order_id"]

    # Submit a sell order, should match the buy
    response = client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "limit",
        "side": "sell",
        "quantity": 1,
        "price": 100
    })
    assert response.status_code == 200
    sell_result = response.json()
    assert sell_result["status"] == "filled"
    assert len(sell_result["trades"]) == 1

    # Get BBO
    response = client.get("/bbo/BTC-USDT")
    assert response.status_code == 200
    data = response.json()
    assert data["best_bid"][0] is None  
    assert data["best_ask"][0] is None

def test_invalid_order_type():
    response = client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "invalidtype",
        "side": "buy",
        "quantity": 1,
        "price": 100
    })
    assert response.status_code == 422  # FastAPI/Pydantic validation error

def test_negative_quantity():
    response = client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "limit",
        "side": "buy",
        "quantity": -1,
        "price": 100
    })
    assert response.status_code == 422

def test_missing_required_field():
    response = client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "limit",
        "quantity": 1,
        "price": 100
    })
    assert response.status_code == 422

def test_orderbook_depth():
    # Place a few orders
    client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "limit",
        "side": "buy",
        "quantity": 2,
        "price": 95
    })
    client.post("/order", json={
        "symbol": "BTC-USDT",
        "order_type": "limit",
        "side": "sell",
        "quantity": 1.5,
        "price": 105
    })
    response = client.get("/orderbook/BTC-USDT")
    assert response.status_code == 200
    data = response.json()
    assert data["bids"][0][0] == 95
    assert data["bids"][0][1] == 2
    assert data["asks"][0][0] == 105
    assert data["asks"][0][1] == 1.5
