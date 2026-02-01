# Crypto Exchange Matching Engine

A high-performance cryptocurrency matching engine implementing strict price-time priority,
multiple order types, and real-time market data via REST and WebSocket APIs.

**Purpose:**  
This project demonstrates exchange-grade order matching mechanics, market data dissemination,
and clean system design for trading infrastructure and fintech systems.

---

## Features

- Fast in-memory matching engine (>60,000 orders/sec, see benchmark)
- Strict FIFO (price-time priority), no trade-throughs
- Supports Market, Limit, IOC, FOK order types
- Live Best Bid/Offer (BBO) and order book depth
- Real-time trade execution stream
- Modern Python/FastAPI + Pydantic v2 for strict validation
- Engine and API endpoint unit tests

---

## Getting Started

### 1. **Clone and Install**

```bash
git clone https://github.com/parasmotwani/crypto_matching_engine.git
cd crypto_matching_engine
pip install -r requirements.txt
```

- **Python 3.10+ required**

### 2. **Run the API**

```bash
uvicorn api.main:app --reload
```

Default: [http://127.0.0.1:8000](http://127.0.0.1:8000)

### 3. **Interactive Docs**

Visit [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)  
(You can place/cancel orders and see schemas.)

---

## API Reference

### 1. **Submit Order**

`POST /order`

**Request JSON:**

```json
{
  "symbol": "BTC-USDT",
  "order_type": "limit", // "market", "limit", "ioc", or "fok"
  "side": "buy", // "buy" or "sell"
  "quantity": 1.0,
  "price": 100 // Required for limit/ioc/fok
}
```

**Response JSON:**

```json
{
  "order_id": "uuid",
  "status": "open", // "filled", "partial", "cancelled", etc.
  "trades": [
    {
      "timestamp": "...",
      "symbol": "BTC-USDT",
      "trade_id": "...",
      "price": 100.0,
      "quantity": 1.0,
      "aggressor_side": "buy",
      "maker_order_id": "...",
      "taker_order_id": "..."
    }
  ]
}
```

---

### 2. **Get Order Book Depth**

`GET /orderbook/{symbol}`

**Response JSON:**

```json
{
  "bids": [[100.0, 2.0], [99.5, 1.0], ...],
  "asks": [[101.0, 1.5], [102.0, 2.0], ...]
}
```

---

### 3. **Get Best Bid/Offer (BBO)**

`GET /bbo/{symbol}`

**Response JSON:**

```json
{
  "symbol": "BTC-USDT",
  "best_bid": [100.0, 2.0],
  "best_ask": [101.0, 1.5]
}
```

---

### 4. **WebSocket: Real-time Market Data**

`ws://127.0.0.1:8000/ws/marketdata/{symbol}`

- Streams L2 order book (`bids`, `asks`) and BBO every second.

---

### 5. **WebSocket: Trade Feed**

`ws://127.0.0.1:8000/ws/trades/{symbol}`

- Streams every trade execution for the symbol in real time.

---

## Benchmark

You can run a benchmark using the included script:

```bash
python benchmark.py
```

---

## Testing

Run all unit and API endpoint tests with:

```bash
pytest
```

---

## Author

- Paras Motwani
- https://www.linkedin.com/in/paras-motwani1/

## Disclaimer

This project is an independent, educational system design exercise.
It is not affiliated with, derived from, or representative of any company or production trading system.
