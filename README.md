# HazeAlpha

Low-volatility ETF basket paper-trading bot for predicted.gg (make.fun predicted-stocks-week-01).
Pool: SPY QQQ IWM DIA XLP XLU XLV SCHD. Total exposure 15-20%, single name 4-5%,
stop -0.6~-0.8%, daily loss halt -0.15%, profit lock +0.12%/+0.20%, flat before close, never overnight.
Quotes via Yahoo chart API; stale quotes pause entries. Orders tagged `mf1.<commit8>.<n>`.
`main.py` copies PREDICTED.json to /output. `bot.py` runs the strategy (DRY_RUN=1 to simulate).
API key via CT_API_KEY env only, never committed.
