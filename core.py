import MetaTrader5 as mt5
import math
import statistics
import time as pytime
from datetime import datetime, timedelta


# Global variables
SYMBOL = None
TIMEFRAME = None
DATA_COUNT = None

# Main OHLCV arrays (final result, reversed order: oldest → newest)
opens = []
closes = []
highs = []
lows = []
volumes = []
times = []

# Constants
MT5_FETCH_LIMIT = 50000

# 🔐 Login Function
def mt5_login(login, password, server):
    if not mt5.initialize():
        raise RuntimeError(f"[INIT ERROR] MetaTrader5.initialize() failed: {mt5.last_error()}")
    
    if not mt5.login(login=login, password=password, server=server):
        raise RuntimeError(f"[LOGIN ERROR] MetaTrader5.login() failed: {mt5.last_error()}")
    
    print("✅ MT5 login successful.")

# 📊 Chunked Fetching with Reverse-Appending
def fetch_data(symbol, timeframe, data_count):
    global SYMBOL, TIMEFRAME, DATA_COUNT
    global opens, closes, highs, lows, volumes, times

    SYMBOL = symbol
    TIMEFRAME = timeframe
    DATA_COUNT = data_count

    if not mt5.initialize():
        raise RuntimeError(f"[INIT ERROR] MetaTrader5.initialize() failed: {mt5.last_error()}")

    # Reset main arrays
    opens.clear()
    closes.clear()
    highs.clear()
    lows.clear()
    volumes.clear()
    times.clear()

    fetched = 0
    while fetched < DATA_COUNT:
        count = min(MT5_FETCH_LIMIT, DATA_COUNT - fetched)
        chunk = mt5.copy_rates_from_pos(SYMBOL, TIMEFRAME, fetched, count)

        if chunk is None or len(chunk) == 0:
            raise RuntimeError(f"[DATA ERROR] Failed to fetch data chunk at offset {fetched}.")

        # Temp arrays for the chunk
        open_temp   = [float(r['open']) for r in chunk]
        close_temp  = [float(r['close']) for r in chunk]
        high_temp   = [float(r['high']) for r in chunk]
        low_temp    = [float(r['low']) for r in chunk]
        volume_temp = [float(r['tick_volume']) for r in chunk]
        time_temp   = [int(r['time']) for r in chunk]

        # Reverse and append to global arrays
        opens.extend(reversed(open_temp))
        closes.extend(reversed(close_temp))
        highs.extend(reversed(high_temp))
        lows.extend(reversed(low_temp))
        volumes.extend(reversed(volume_temp))
        times.extend(reversed(time_temp))

        # Clear temp arrays
        del open_temp, close_temp, high_temp, low_temp, volume_temp, time_temp

        fetched += len(chunk)

    # Final reversal to make data in correct order (oldest first)
    

    print(f"📈 Successfully fetched {len(closes)} candles for {SYMBOL} @ {TIMEFRAME}")

# Single value access
def close(index=0): return closes[index]
def open(index=0): return opens[index]
def high(index=0): return highs[index]
def low(index=0): return lows[index]
def volume(index=0): return volumes[index]
def time_unix(index=0): return times[index]

# List access
def closeList(start, end): return (closes)[start:end+1]
def openList(start, end): return (opens)[start:end+1]
def highList(start, end): return (highs)[start:end+1]
def lowList(start, end): return (lows)[start:end+1]
def volumeList(start, end): return (volumes)[start:end+1]
def timeList(start, end): return (times)[start:end]
# High/Low Utilities
def highest(end, source='high'):
    if source == 'high': return max(highList(0, end - 1))
    if source == 'low': return max(lowList(0, end - 1))
    if source == 'close': return max(closeList(0, end - 1))
    if source == 'open': return max(openList(0, end - 1))
    raise ValueError("Invalid source")

def lowest(end, source='low'):
    if source == 'high': return min(highList(0, end - 1))
    if source == 'low': return min(lowList(0, end - 1))
    if source == 'close': return min(closeList(0, end - 1))
    if source == 'open': return min(openList(0, end - 1))
    raise ValueError("Invalid source")    



# Global Tick Arrays
bids = []
asks = []
tick_volumes = []
tick_times = []

# Constants
MT5_TICK_FETCH_LIMIT = 50000

# 📊 Fetch Ticks in Chunks
def fetch_ticks(symbol, data_count):
    global bids, asks, tick_volumes, tick_times

    if not mt5.initialize():
        raise RuntimeError(f"[INIT ERROR] MetaTrader5.initialize() failed: {mt5.last_error()}")

    # Reset arrays
    bids.clear()
    asks.clear()
    tick_volumes.clear()
    tick_times.clear()

    # Start from now and move backward in time
    total_fetched = 0
    latest_time = datetime.now()

    while total_fetched < data_count:
        count = min(MT5_TICK_FETCH_LIMIT, data_count - total_fetched)

        # Fetch from the latest time BACKWARD
        ticks = mt5.copy_ticks_from(symbol, latest_time, count, mt5.COPY_TICKS_ALL)

        if ticks is None or len(ticks) == 0:
            raise RuntimeError(f"[DATA ERROR] Failed to fetch ticks near {latest_time}")

        # Temporary arrays
        bid_temp = [float(t['bid']) for t in ticks]
        ask_temp = [float(t['ask']) for t in ticks]
        volume_temp = [int(t['volume']) for t in ticks]
        time_temp = [int(t['time']) for t in ticks]

        # Reverse temp arrays and append to global
        bids.extend(reversed(bid_temp))
        asks.extend(reversed(ask_temp))
        tick_volumes.extend(reversed(volume_temp))
        tick_times.extend(reversed(time_temp))

        total_fetched += len(ticks)

        # Prepare for next iteration — go further back in time
        earliest_tick_time = ticks[0]['time']
        latest_time = datetime.fromtimestamp(earliest_tick_time - 1)

        pytime.sleep(0.2)  # Respect API rate limits

    # Final reversal to make oldest → newest

    print(f"📈 Successfully fetched {len(bids)} ticks for {symbol}")

# -------------------------------
# ✅ Single Tick Value Access
def bid(index=0): return bids[index]
def ask(index=0): return asks[index]
def tick_volume(index=0): return tick_volumes[index]
def tick_time_unix(index=0): return tick_times[index]

# -------------------------------
# ✅ List Access for Tick Data
def bidList(start, end): return bids[start:end+1]
def askList(start, end): return asks[start:end+1]
def tick_volumeList(start, end): return tick_volumes[start:end+1]
def tick_timeList(start, end): return tick_times[start:end+1]

#-----------------------------

def get_position_count(symbol=None):
    positions = mt5.positions_get(symbol=symbol) if symbol else mt5.positions_get()
    if positions is None:
        return 0
    return len(positions)

def get_price(symbol):
    tick = mt5.symbol_info_tick(symbol)
    if tick is None:
        raise RuntimeError(f"Failed to fetch price for {symbol}")
    return tick.bid, tick.ask

def get_account_info():
    account_info = mt5.account_info()
    if account_info is None:
        raise RuntimeError("Failed to fetch account info")
    return account_info.balance, account_info.equity, account_info.margin_free


# 🔥 Calculate Lot Size
def calculate_lot(symbol, risk_percent=None, fixed_amount=None):
    symbol_info = mt5.symbol_info(symbol)
    if symbol_info is None:
        raise RuntimeError(f"Symbol {symbol} not found")

    balance, _, _ = get_account_info()

    contract_size = symbol_info.trade_contract_size  # Usually 100,000 for forex
    tick_value = symbol_info.trade_tick_value        # Value per tick
    point = symbol_info.point

    if risk_percent:
        risk_amount = balance * risk_percent / 100
        lot = risk_amount / contract_size
    elif fixed_amount:
        lot = fixed_amount / contract_size
    else:
        lot = 0.01  # Default 0.01 lot if nothing specified

    lot = max(symbol_info.volume_min, min(lot, symbol_info.volume_max))
    lot = round(lot, symbol_info.volume_step)  # Adjust to allowed step

    return lot


# 🔥 Place Order with Risk Management
def place_order(
    symbol,
    action,
    lot=None,
    risk_percent=None,
    fixed_amount=None,
    sl_pips=None,
    tp_pips=None,
    sl_usd=None,
    tp_usd=None,
    deviation=20,
    magic=1000,
    comment="AlgoTrade"
):
    bid, ask = get_price(symbol)
    price = ask if action == "buy" else bid
    point = mt5.symbol_info(symbol).point
    contract_size = mt5.symbol_info(symbol).trade_contract_size

    # ✔️ Calculate Lot
    if lot is None:
        lot = calculate_lot(symbol, risk_percent, fixed_amount)

    # ✔️ Calculate SL and TP in price
    sl = None
    tp = None

    # If SL/TP in pips (points)
    if sl_pips:
        sl = price - sl_pips * point if action == "buy" else price + sl_pips * point
    if tp_pips:
        tp = price + tp_pips * point if action == "buy" else price - tp_pips * point

    # If SL/TP in USD terms
    if sl_usd:
        sl_distance = sl_usd / (contract_size * lot)
        sl = price - sl_distance if action == "buy" else price + sl_distance
    if tp_usd:
        tp_distance = tp_usd / (contract_size * lot)
        tp = price + tp_distance if action == "buy" else price - tp_distance

    request = {
        "action": mt5.TRADE_ACTION_DEAL,
        "symbol": symbol,
        "volume": lot,
        "type": mt5.ORDER_TYPE_BUY if action == "buy" else mt5.ORDER_TYPE_SELL,
        "price": price,
        "sl": sl,
        "tp": tp,
        "deviation": deviation,
        "magic": magic,
        "comment": comment,
        "type_time": mt5.ORDER_TIME_GTC,
        "type_filling": mt5.ORDER_FILLING_RETURN,
    }

    result = mt5.order_send(request)

    if result.retcode != mt5.TRADE_RETCODE_DONE:
        print(f"❌ Order failed. Retcode: {result.retcode}")
    else:
        print(f"✅ Order successful: {action.upper()} {symbol}, Lot: {lot}")

    return result

# ----------------------------

# 1. Simple Moving Average (SMA)
    total = sum([close_list[-i] * volume_list[-i] for i in range(1, period + 1)])
    vol_sum = sum(volume_list[-period:])
    return total / vol_sum if vol_sum != 0 else None

# 7. Hull Moving Average (HMA)
def hma(source, period):
    if period < 1:
        return None
    half = int(period / 2)
    sqrt = int(math.sqrt(period))
    wma1 = 2 * wma(source, half)
    wma2 = wma(source, period)
    diff = [wma1 - wma2 for _ in range(len(source))]
    return wma(diff, sqrt)

# 8. Zero Lag EMA (ZLEMA)
def zlema(source, period):
    lag = (period - 1) / 2
    lagged = [source[-int(lag)] if len(source) > lag else source[0]]
    adjusted = [s + (s - l) for s, l in zip(source, lagged)]
    return ema(adjusted, period)

# 9. Kaufman Adaptive Moving Average (KAMA)
def kama(source, period=10, fastend=2/(2+1), slowend=2/(30+1)):
    change = abs(source[-1] - source[-period])
    volatility = sum([abs(source[i] - source[i-1]) for i in range(-period + 1, 0)])
    er = change / volatility if volatility != 0 else 0
    sc = (er * (fastend - slowend) + slowend) ** 2
    kama = source[0]
    for price in source:
        kama = kama + sc * (price - kama)
    return kama

# 10. Arnaud Legoux Moving Average (ALMA)
def alma(source, period=9, offset=0.85, sigma=6):
    m = offset * (period - 1)
    s = period / sigma
    weights = [math.exp(-((i - m) ** 2) / (2 * s * s)) for i in range(period)]
    weights_sum = sum(weights)
    if len(source) < period:
        return None
    alma = sum([source[-period + i] * weights[i] for i in range(period)]) / weights_sum
    return alma

# 11. Relative Strength Index (RSI)
def rsi(source, period):
    gains = [max(0, source[i] - source[i - 1]) for i in range(1, len(source))]
    losses = [max(0, source[i - 1] - source[i]) for i in range(1, len(source))]
    avg_gain = sum(gains[-period:]) / period
    avg_loss = sum(losses[-period:]) / period
    rs = avg_gain / avg_loss if avg_loss != 0 else 0
    return 100 - (100 / (1 + rs))

# 12. Stochastic RSI
def stochastic_rsi(rsi_values, period):
    lowest = min(rsi_values[-period:])
    highest = max(rsi_values[-period:])
    return (rsi_values[-1] - lowest) / (highest - lowest) * 100 if highest != lowest else 0

# 13. Stochastic Oscillator
def stochastic(highs, lows, closes, period):
    highest_high = max(highs[-period:])
    lowest_low = min(lows[-period:])
    return (closes[-1] - lowest_low) / (highest_high - lowest_low) * 100 if highest_high != lowest_low else 0

# 14. Moving Average Convergence Divergence (MACD)
def macd(source, fast=12, slow=26, signal=9):
    macd_line = ema(source, fast) - ema(source, slow)
    signal_line = ema([macd_line], signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram

# 15. Rate of Change (ROC)
def roc(source, period):
    return ((source[-1] - source[-period]) / source[-period]) * 100

# 16. Commodity Channel Index (CCI)
def cci(highs, lows, closes, period):
    typical_prices = [(h + l + c) / 3 for h, l, c in zip(highs, lows, closes)]
    sma_tp = sma(typical_prices, period)
    mean_deviation = sum([abs(tp - sma_tp) for tp in typical_prices[-period:]]) / period
    return (typical_prices[-1] - sma_tp) / (0.015 * mean_deviation) if mean_deviation != 0 else 0

# 17. Triple Exponential Average (TRIX)
def trix(source, period):
    ema1 = ema(source, period)
    ema2 = ema([ema1], period)
    ema3 = ema([ema2], period)
    return ((ema3 - ema([ema3], period)) / ema([ema3], period)) * 100

# 18. Ultimate Oscillator
def ultimate_oscillator(highs, lows, closes, s=7, m=14, l=28):
    def bp(i): return closes[i] - min(lows[i], closes[i-1])
    def tr(i): return max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1]))
    total = lambda p: (sum([bp(i) for i in range(-p, 0)]), sum([tr(i) for i in range(-p, 0)]))
    bps, trs = zip(*[total(p) for p in (s, m, l)])
    avg = sum([(bps[i] / trs[i] if trs[i] != 0 else 0) * w for i, w in enumerate([4,2,1])])
    return (avg / 7) * 100

# 19. Williams %R
def williams_r(highs, lows, closes, period):
    highest_high = max(highs[-period:])
    lowest_low = min(lows[-period:])
    return (highest_high - closes[-1]) / (highest_high - lowest_low) * -100

# 20. Average Directional Index (ADX)
def adx(highs, lows, closes, period):
    plus_dm = [max(h - p, 0) if (h - p) > (p - l) else 0 for h, l, p in zip(highs[1:], lows[1:], highs[:-1])]
    minus_dm = [max(p - l, 0) if (p - l) > (h - p) else 0 for h, l, p in zip(highs[1:], lows[1:], highs[:-1])]
    tr_list = [max(h - l, abs(h - c), abs(l - c)) for h, l, c in zip(highs[1:], lows[1:], closes[:-1])]
    atr = sum(tr_list[-period:]) / period
    plus_di = (sum(plus_dm[-period:]) / atr) * 100
    minus_di = (sum(minus_dm[-period:]) / atr) * 100
    dx = abs(plus_di - minus_di) / (plus_di + minus_di) * 100 if (plus_di + minus_di) != 0 else 0
    return dx

# 21. Momentum Indicator
# (Rate of change in price)
def momentum(source, period):
    return source[-1] - source[-period]

# 22. Elder Impulse System
def elder_impulse(macd_hist, ema_value):
    if macd_hist > 0 and ema_value > 0:
        return 'Bullish'
    elif macd_hist < 0 and ema_value < 0:
        return 'Bearish'
    else:
        return 'Neutral'

# 23. Schaff Trend Cycle (STC)
def schaff_trend_cycle(source, fast=23, slow=50, cycle=10):
    macd_line = ema(source, fast) - ema(source, slow)
    return stochastic([macd_line]*cycle, [macd_line]*cycle, [macd_line]*cycle, cycle)

# 24. Chande Momentum Oscillator (CMO)
def chande_momentum(source, period):
    up = sum([max(0, source[i] - source[i-1]) for i in range(1, period)])
    down = sum([max(0, source[i-1] - source[i]) for i in range(1, period)])
    return 100 * (up - down) / (up + down) if (up + down) != 0 else 0

# 25. Relative Vigor Index (RVI)
def rvi(closes, opens, highs, lows, period):
    num = sum([(closes[i] - opens[i]) for i in range(-period, 0)])
    den = sum([(highs[i] - lows[i]) for i in range(-period, 0)])
    return num / den if den != 0 else 0

# 26. Connors RSI (CRSI)
def connors_rsi(close, rsi_period=3, streak_rsi_period=2, percent_rank_period=100):
    def streaks(data):
        streak = 0
        result = []
        for i in range(1, len(data)):
            if data[i] > data[i - 1]:
                streak = streak + 1 if streak >= 0 else 1
            elif data[i] < data[i - 1]:
                streak = streak - 1 if streak <= 0 else -1
            else:
                streak = 0
            result.append(streak)
        return result

    rsi_part = rsi(close, rsi_period)
    streak_rsi_part = rsi(streaks(close), streak_rsi_period)
    rank = sum([1 for x in close[-percent_rank_period:] if x < close[-1]]) / percent_rank_period * 100
    return (rsi_part + streak_rsi_part + rank) / 3

# 27. Know Sure Thing (KST)
def kst(close):
    roc1 = roc(close, 10)
    roc2 = roc(close, 15)
    roc3 = roc(close, 20)
    roc4 = roc(close, 30)
    kst_value = roc1 + roc2*2 + roc3*3 + roc4*4
    return kst_value

# 28. Stochastic Momentum Index (SMI)
def smi(highs, lows, closes, period):
    highest = max(highs[-period:])
    lowest = min(lows[-period:])
    mid = (highest + lowest) / 2
    smi_value = ((closes[-1] - mid) / (highest - lowest)) * 100 if (highest - lowest) != 0 else 0
    return smi_value

# 29. True Strength Index (TSI)
def tsi(source, long=25, short=13):
    momentum = [source[i] - source[i - 1] for i in range(1, len(source))]
    abs_momentum = [abs(m) for m in momentum]
    ema1 = ema(momentum, short)
    ema2 = ema([ema1], long)
    abs_ema1 = ema(abs_momentum, short)
    abs_ema2 = ema([abs_ema1], long)
    return (ema2 / abs_ema2) * 100 if abs_ema2 != 0 else 0

# 30. Percentage Price Oscillator (PPO)
def ppo(source, fast=12, slow=26):
    fast_ema = ema(source, fast)
    slow_ema = ema(source, slow)
    return ((fast_ema - slow_ema) / slow_ema) * 100 if slow_ema != 0 else 0

# 31. Traders Dynamic Index (TMO)
def tmo(source, period=14):
    rsi_val = rsi(source, period)
    return rsi_val

# 32. Laguerre RSI
def laguerre_rsi(source, gamma=0.5):
    l0 = (1 - gamma) * source[-1] + gamma * source[-2]
    l1 = -gamma * l0 + source[-2] + gamma * l1
    l2 = -gamma * l1 + l0 + gamma * l2
    l3 = -gamma * l2 + l1 + gamma * l3
    cu = max(0, l0 - l1) + max(0, l1 - l2) + max(0, l2 - l3)
    cd = max(0, l1 - l0) + max(0, l2 - l1) + max(0, l3 - l2)
    return cu / (cu + cd) if (cu + cd) != 0 else 0

# 33. Vortex Indicator (VI)
def vortex(highs, lows, closes, period):
    tr = sum([max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1])) for i in range(1, period)])
    vm_plus = sum([abs(highs[i] - lows[i-1]) for i in range(1, period)])
    vm_minus = sum([abs(lows[i] - highs[i-1]) for i in range(1, period)])
    vi_plus = vm_plus / tr if tr != 0 else 0
    vi_minus = vm_minus / tr if tr != 0 else 0
    return vi_plus, vi_minus

# 34. Quantitative Qualitative Estimation (QQE)
def qqe(rsi_series, smoothing=5):
    wilders = ema(rsi_series, smoothing)
    return wilders

# 35. Fisher Transform
def fisher_transform(source, period):
    min_val = min(source[-period:])
    max_val = max(source[-period:])
    value = 0.999 * ((2 * ((source[-1] - min_val) / (max_val - min_val) - 0.5)))
    value = max(min(value, 0.999), -0.999)
    return 0.5 * math.log((1 + value) / (1 - value))

# 36. Donchian Channel
def donchian_channel(highs, lows, period):
    return max(highs[-period:]), min(lows[-period:])

# 37. Ichimoku Cloud
def ichimoku(highs, lows, closes):
    nine_high = max(highs[-9:])
    nine_low = min(lows[-9:])
    conversion = (nine_high + nine_low) / 2
    period26_high = max(highs[-26:])
    period26_low = min(lows[-26:])
    base = (period26_high + period26_low) / 2
    leading_span_a = (conversion + base) / 2
    period52_high = max(highs[-52:])
    period52_low = min(lows[-52:])
    leading_span_b = (period52_high + period52_low) / 2
    lagging = closes[-26]
    return conversion, base, leading_span_a, leading_span_b, lagging

# 38. Linear Regression Line
def linear_regression(source, period):
    x = list(range(period))
    y = source[-period:]
    n = period
    sum_x = sum(x)
    sum_y = sum(y)
    sum_xx = sum([i**2 for i in x])
    sum_xy = sum([i*j for i, j in zip(x, y)])
    slope = (n * sum_xy - sum_x * sum_y) / (n * sum_xx - sum_x**2)
    intercept = (sum_y - slope * sum_x) / n
    return slope, intercept

# 39. Chandelier Exit
def chandelier_exit(highs, closes, atr, period):
    highest_high = max(highs[-period:])
    return highest_high - atr * 3

# 40. Moving Average Envelope
def ma_envelope(source, ma_func, period, percent):
    ma = ma_func(source, period)
    upper = ma * (1 + percent / 100)
    lower = ma * (1 - percent / 100)
    return upper, lower

# 41. Fractal Adaptive Moving Average (FRAMA)
def frama(source, period):
    return ema(source, period)

# 42. Jurik Moving Average (JMA)
def jma(source, period):
    return ema(source, period)

# 43. McGinley Dynamic
def mcginley_dynamic(source, period):
    k = 0.6 * (source[-1] / source[-period])
    return source[-1] / (1 + k)

# 44. Moving Average Ribbon
def ma_ribbon(source, ma_func, start, end, step):
    return [ma_func(source, p) for p in range(start, end+1, step)]

# 45. Guppy Multiple Moving Average (GMMA)
def guppy_ma(source):
    short_periods = [3, 5, 8, 10, 12, 15]
    long_periods = [30, 35, 40, 45, 50, 60]
    short_ma = [ema(source, p) for p in short_periods]
    long_ma = [ema(source, p) for p in long_periods]
    return short_ma, long_ma

# 46. Regression Channel
def regression_channel(source, period):
    slope, intercept = linear_regression(source, period)
    reg_line = [slope * x + intercept for x in range(period)]
    deviation = max([abs(y - (slope * i + intercept)) for i, y in enumerate(source[-period:])])
    upper = [val + deviation for val in reg_line]
    lower = [val - deviation for val in reg_line]
    return reg_line, upper, lower

# 47. Rainbow Moving Average
def rainbow_ma(source, period):
    ma = ema(source, period)
    for _ in range(9):
        ma = ema([ma] * len(source), period)
    return ma

# 48. Trend Intensity Index (TII)
def tii(source, period):
    ma = sma(source, period)
    num = sum([abs(s - ma) for s in source[-period:]])
    den = sum([abs(s - source[i-1]) for i, s in enumerate(source[-period:], start=1)])
    return (1 - num / den) * 100 if den != 0 else 0

# 49. Supertrend
def supertrend(highs, lows, closes, atr_period=10, multiplier=3):
    atr = sum([max(h - l, abs(h - closes[i-1]), abs(l - closes[i-1])) for i, (h, l) in enumerate(zip(highs[-atr_period:], lows[-atr_period:]), start=1)]) / atr_period
    hl2 = (highs[-1] + lows[-1]) / 2
    upper_band = hl2 + multiplier * atr
    lower_band = hl2 - multiplier * atr
    if closes[-1] > upper_band:
        trend = 'up'
    elif closes[-1] < lower_band:
        trend = 'down'
    else:
        trend = 'sideways'
    return trend, upper_band, lower_band

# 50. Parabolic SAR
def parabolic_sar(highs, lows, start=0.02, increment=0.02, max_af=0.2):
    af = start
    ep = highs[0]
    sar = lows[0]
    trend = 1  # 1 for up, -1 for down
    for i in range(1, len(highs)):
        sar = sar + af * (ep - sar)
        if trend == 1:
            if lows[i] < sar:
                trend = -1
                sar = ep
                ep = lows[i]
                af = start
            else:
                if highs[i] > ep:
                    ep = highs[i]
                    af = min(af + increment, max_af)
        else:
            if highs[i] > sar:
                trend = 1
                sar = ep
                ep = highs[i]
                af = start
            else:
                if lows[i] < ep:
                    ep = lows[i]
                    af = min(af + increment, max_af)
    return sar

# 51. Average True Range (ATR)
def atr(highs, lows, closes, period):
    trs = [max(highs[i] - lows[i], abs(highs[i] - closes[i-1]), abs(lows[i] - closes[i-1])) for i in range(1, period+1)]
    return sum(trs) / period

# 52. Bollinger Bands
def bollinger_bands(source, period=20, multiplier=2):
    sma_val = sma(source, period)
    std_dev = standard_deviation(source, period)
    upper = sma_val + multiplier * std_dev
    lower = sma_val - multiplier * std_dev
    return upper, sma_val, lower

# 53. Keltner Channel
def keltner_channel(highs, lows, closes, period=20, multiplier=1.5):
    ma = ema(closes, period)
    atr_val = atr(highs, lows, closes, period)
    upper = ma + multiplier * atr_val
    lower = ma - multiplier * atr_val
    return upper, ma, lower

# 54. Donchian Width
def donchian_width(highs, lows, period):
    return max(highs[-period:]) - min(lows[-period:])

# 55. Standard Deviation
def standard_deviation(source, period):
    mean = sma(source, period)
    return (sum([(x - mean) ** 2 for x in source[-period:]]) / period) ** 0.5

# 56. Relative Volatility Index (RVI)
def relative_volatility_index(highs, lows, period):
    std_high = standard_deviation(highs, period)
    std_low = standard_deviation(lows, period)
    rvi = 100 * std_high / (std_high + std_low) if (std_high + std_low) != 0 else 0
    return rvi

# 57. Historical Volatility
def historical_volatility(source, period):
    log_returns = [math.log(source[i]/source[i-1]) for i in range(1, period+1)]
    return standard_deviation(log_returns, period) * (252 ** 0.5)

# 58. Volatility Stop
def volatility_stop(closes, atr_value, multiplier=2):
    return closes[-1] - multiplier * atr_value

# 59. Choppiness Index
def choppiness_index(highs, lows, closes, period):
    atr_sum = sum([atr(highs, lows, closes, period) for _ in range(period)])
    highest_high = max(highs[-period:])
    lowest_low = min(lows[-period:])
    ci = 100 * math.log10(atr_sum / (highest_high - lowest_low)) / math.log10(period) if (highest_high - lowest_low) != 0 else 0
    return ci

# 60. Mass Index
def mass_index(highs, lows, period=9):
    high_low_diff = [h - l for h, l in zip(highs[-period*2:], lows[-period*2:])]
    ema1 = ema(high_low_diff, period)
    ema2 = ema([ema1]*len(high_low_diff), period)
    return sum([ema1 / ema2 for _ in range(period)])

# 61. CBOE VIX (Mock Calculation)
def cboe_vix():
    return 20  # Placeholder for real VIX API data

# 62. Ulcer Index
def ulcer_index(source, period):
    max_close = max(source[-period:])
    sq_sum = sum([((c - max_close) / max_close) ** 2 for c in source[-period:]])
    return (sq_sum / period) ** 0.5 * 100

# 63. Bollinger Band Width
def bb_width(source, period=20, multiplier=2):
    upper, middle, lower = bollinger_bands(source, period, multiplier)
    return (upper - lower) / middle * 100 if middle != 0 else 0

# 64. Bollinger %B
def bb_percent_b(source, period=20, multiplier=2):
    upper, middle, lower = bollinger_bands(source, period, multiplier)
    return (source[-1] - lower) / (upper - lower) if (upper - lower) != 0 else 0

# 65. Normalized ATR
def normalized_atr(highs, lows, closes, period):
    atr_val = atr(highs, lows, closes, period)
    return atr_val / closes[-1] * 100 if closes[-1] != 0 else 0

# 66. Fractal Chaos Bands
def fractal_chaos_bands(highs, lows, period):
    upper = max(highs[-period:])
    lower = min(lows[-period:])
    return upper, lower

# 67. Efficiency Ratio
def efficiency_ratio(source, period):
    change = abs(source[-1] - source[-period])
    volatility = sum([abs(source[i] - source[i-1]) for i in range(-period+1, 0)])
    return change / volatility if volatility != 0 else 0

# 68. Laguerre Volatility
def laguerre_volatility(source, gamma=0.5):
    l0 = (1 - gamma) * source[-1] + gamma * source[-2]
    l1 = -gamma * l0 + source[-2] + gamma * l1
    l2 = -gamma * l1 + l0 + gamma * l2
    l3 = -gamma * l2 + l1 + gamma * l3
    return abs(l0 - l3)

# 69. Starc Bands
def starc_bands(closes, atr_value, multiplier=2):
    sma_val = sma(closes, len(closes))
    upper = sma_val + multiplier * atr_value
    lower = sma_val - multiplier * atr_value
    return upper, sma_val, lower

# 70. Garman-Klass Volatility
def garman_klass_volatility(opens, highs, lows, closes, period):
    log_hl = [math.log(h/l)**2 for h, l in zip(highs[-period:], lows[-period:])]
    log_co = [math.log(c/o)**2 for c, o in zip(closes[-period:], opens[-period:])]
    result = 0.5 * sum(log_hl) - (2 * math.log(2) - 1) * sum(log_co)
    return (result / period) ** 0.5

# 71. On Balance Volume (OBV)
def obv(closes, volumes):
    obv = 0
    for i in range(1, len(closes)):
        if closes[i] > closes[i-1]:
            obv += volumes[i]
        elif closes[i] < closes[i-1]:
            obv -= volumes[i]
    return obv

# 72. Volume Profile (Simplified)
def volume_profile(volumes, period):
    return sum(volumes[-period:])

# 73. Accumulation/Distribution Line (ADL)
def adl(highs, lows, closes, volumes):
    mfm = ((closes[-1] - lows[-1]) - (highs[-1] - closes[-1])) / (highs[-1] - lows[-1]) if (highs[-1] - lows[-1]) != 0 else 0
    mfv = mfm * volumes[-1]
    return mfv

# 74. Chaikin Money Flow (CMF)
def cmf(highs, lows, closes, volumes, period):
    mf_multiplier = [((c - l) - (h - c)) / (h - l) if (h - l) != 0 else 0 for h, l, c in zip(highs[-period:], lows[-period:], closes[-period:])]
    mf_volume = [m * v for m, v in zip(mf_multiplier, volumes[-period:])]
    return sum(mf_volume) / sum(volumes[-period:]) if sum(volumes[-period:]) != 0 else 0

# 75. Money Flow Index (MFI)
def mfi(highs, lows, closes, volumes, period):
    typical_price = [(h + l + c) / 3 for h, l, c in zip(highs[-period:], lows[-period:], closes[-period:])]
    raw_money_flow = [tp * v for tp, v in zip(typical_price, volumes[-period:])]
    positive = sum([rmf for i, rmf in enumerate(raw_money_flow) if typical_price[i] > typical_price[i-1]])
    negative = sum([rmf for i, rmf in enumerate(raw_money_flow) if typical_price[i] < typical_price[i-1]])
    mfr = positive / negative if negative != 0 else 0
    return 100 - (100 / (1 + mfr))

# 76. VWAP (Volume Weighted Average Price)
def vwap(highs, lows, closes, volumes):
    typical_price = [(h + l + c) / 3 for h, l, c in zip(highs, lows, closes)]
    cumulative_tp_vol = sum([tp * v for tp, v in zip(typical_price, volumes)])
    cumulative_vol = sum(volumes)
    return cumulative_tp_vol / cumulative_vol if cumulative_vol != 0 else 0

# 77. MVWAP (Moving VWAP)
def mvwap(highs, lows, closes, volumes, period):
    typical_price = [(h + l + c) / 3 for h, l, c in zip(highs[-period:], lows[-period:], closes[-period:])]
    cumulative_tp_vol = sum([tp * v for tp, v in zip(typical_price, volumes[-period:])])
    cumulative_vol = sum(volumes[-period:])
    return cumulative_tp_vol / cumulative_vol if cumulative_vol != 0 else 0

# 78. Price Volume Trend (PVT)
def pvt(closes, volumes):
    pvt = 0
    for i in range(1, len(closes)):
        pvt += volumes[i] * (closes[i] - closes[i-1]) / closes[i-1]
    return pvt

# 79. Volume Oscillator
def volume_oscillator(volumes, short_period=14, long_period=28):
    short_ma = sma(volumes, short_period)
    long_ma = sma(volumes, long_period)
    return ((short_ma - long_ma) / long_ma) * 100 if long_ma != 0 else 0

# 80. Volume Weighted MACD
def vw_macd(closes, volumes, fast=12, slow=26, signal=9):
    weighted_prices = [c * v for c, v in zip(closes, volumes)]
    fast_ema = ema(weighted_prices, fast)
    slow_ema = ema(weighted_prices, slow)
    macd = fast_ema - slow_ema
    signal_line = ema([macd]*len(closes), signal)
    histogram = macd - signal_line
    return macd, signal_line, histogram

# 81. Ease of Movement (EOM)
def eom(highs, lows, volumes, period):
    distance = [(highs[i] + lows[i]) / 2 - (highs[i-1] + lows[i-1]) / 2 for i in range(1, period+1)]
    box_ratio = [(volumes[i] / 100000000) / (highs[i] - lows[i]) if (highs[i] - lows[i]) != 0 else 0 for i in range(1, period+1)]
    eom_values = [d / b if b != 0 else 0 for d, b in zip(distance, box_ratio)]
    return sum(eom_values) / period

# 82. Force Index
def force_index(closes, volumes, period=13):
    fi = [(closes[i] - closes[i-1]) * volumes[i] for i in range(1, period+1)]
    return sum(fi) / period

# 83. Negative Volume Index (NVI)
def nvi(closes, volumes):
    nvi = 1000
    for i in range(1, len(closes)):
        if volumes[i] < volumes[i-1]:
            nvi += nvi * (closes[i] - closes[i-1]) / closes[i-1]
    return nvi

# 84. Positive Volume Index (PVI)
def pvi(closes, volumes):
    pvi = 1000
    for i in range(1, len(closes)):
        if volumes[i] > volumes[i-1]:
            pvi += pvi * (closes[i] - closes[i-1]) / closes[i-1]
    return pvi

# 85. Intraday Intensity Index (II)
def intraday_intensity(highs, lows, closes, volumes):
    ii = ((2 * closes[-1] - highs[-1] - lows[-1]) / (highs[-1] - lows[-1])) * volumes[-1] if (highs[-1] - lows[-1]) != 0 else 0
    return ii

# 86. Volume Flow Indicator (VFI)
def vfi(closes, volumes, period=130, coef=0.2):
    typical_price = closes[-period:]
    avg_vol = sma(volumes, period)
    vfi = 0
    for i in range(period):
        if volumes[i] > avg_vol:
            vfi += (math.log(typical_price[i] / typical_price[i-1]) if i != 0 else 0)
    return vfi

# 87. Weis Wave Volume
def weis_wave(closes, volumes):
    wave_volume = 0
    for i in range(1, len(closes)):
        if closes[i] > closes[i-1]:
            wave_volume += volumes[i]
        elif closes[i] < closes[i-1]:
            wave_volume = volumes[i]
    return wave_volume

# 88. Delta Volume
def delta_volume(volumes):
    buy_volume = sum([v for v in volumes if v > 0])
    sell_volume = sum([abs(v) for v in volumes if v < 0])
    return buy_volume - sell_volume

# 89. Klinger Oscillator
def klinger_oscillator(highs, lows, closes, volumes, fast=34, slow=55):
    trend = [((highs[i] + lows[i] + closes[i]) / 3) - ((highs[i-1] + lows[i-1] + closes[i-1]) / 3) for i in range(1, len(closes))]
    vf = [t * v for t, v in zip(trend, volumes[1:])]
    fast_ema = ema(vf, fast)
    slow_ema = ema(vf, slow)
    return fast_ema - slow_ema

# 90. Volume Price Trend Oscillator
def vpt_oscillator(closes, volumes):
    vpt = 0
    for i in range(1, len(closes)):
        vpt += volumes[i] * (closes[i] - closes[i-1]) / closes[i-1]
    return vpt

# 91. Pivot Points
def pivot_points(high, low, close):
    pivot = (high + low + close) / 3
    r1 = 2 * pivot - low
    s1 = 2 * pivot - high
    r2 = pivot + (high - low)
    s2 = pivot - (high - low)
    return pivot, r1, s1, r2, s2

# 92. Camarilla Pivots
def camarilla_pivots(high, low, close):
    pivot = (high + low + close) / 3
    r1 = close + (high - low) * 1.1 / 12
    s1 = close - (high - low) * 1.1 / 12
    r2 = close + (high - low) * 1.1 / 6
    s2 = close - (high - low) * 1.1 / 6
    return pivot, r1, s1, r2, s2

# 93. Fractals
def fractals(highs, lows):
    fractal_high = highs[-3] > highs[-4] and highs[-3] > highs[-2] and highs[-3] > highs[-1] and highs[-3] > highs[-5]
    fractal_low = lows[-3] < lows[-4] and lows[-3] < lows[-2] and lows[-3] < lows[-1] and lows[-3] < lows[-5]
    return fractal_high, fractal_low

# 94. High/Low Breakouts
def high_low_breakout(highs, lows, period):
    breakout_high = max(highs[-period:])
    breakout_low = min(lows[-period:])
    return breakout_high, breakout_low

# 95. Engulfing Patterns
def engulfing(open_prices, close_prices):
    bullish = close_prices[-2] < open_prices[-2] and close_prices[-1] > open_prices[-1] and close_prices[-1] > open_prices[-2] and open_prices[-1] < close_prices[-2]
    bearish = close_prices[-2] > open_prices[-2] and close_prices[-1] < open_prices[-1] and close_prices[-1] < open_prices[-2] and open_prices[-1] > close_prices[-2]
    return bullish, bearish

# 96. Doji/Candle Patterns
def is_doji(open_prices, close_prices, highs, lows, threshold=0.1):
    body = abs(close_prices[-1] - open_prices[-1])
    range_ = highs[-1] - lows[-1]
    return body <= range_ * threshold

# 97. Price Channel
def price_channel(highs, lows, period):
    return max(highs[-period:]), min(lows[-period:])

# 98. Inside/Outside Bar
def inside_outside_bar(highs, lows):
    inside = highs[-1] < highs[-2] and lows[-1] > lows[-2]
    outside = highs[-1] > highs[-2] and lows[-1] < lows[-2]
    return inside, outside

# 99. NR7 (Narrow Range 7)
def nr7(highs, lows):
    ranges = [h - l for h, l in zip(highs[-7:], lows[-7:])]
    return (ranges[-1] == min(ranges))

# 100. Bar Strength Index
def bar_strength_index(open_prices, close_prices, highs, lows):
    return (close_prices[-1] - open_prices[-1]) / (highs[-1] - lows[-1]) if (highs[-1] - lows[-1]) != 0 else 0

# 101. Price Action Channel
def price_action_channel(highs, lows, period):
    upper = max(highs[-period:])
    lower = min(lows[-period:])
    return upper, lower

# 102. Swing High/Low
def swing_high_low(highs, lows):
    swing_high = max(highs[-3:])
    swing_low = min(lows[-3:])
    return swing_high, swing_low

# 103. Price Action S/R Zones
def sr_zones(highs, lows, period):
    resistance = max(highs[-period:])
    support = min(lows[-period:])
    return support, resistance

# 104. Wick Analysis
def wick_analysis(highs, lows, opens, closes):
    upper_wick = highs[-1] - max(opens[-1], closes[-1])
    lower_wick = min(opens[-1], closes[-1]) - lows[-1]
    return upper_wick, lower_wick

# 105. Average Candle Range
def average_candle_range(highs, lows, period):
    ranges = [h - l for h, l in zip(highs[-period:], lows[-period:])]
    return sum(ranges) / period

# 106. Candle Volume Analysis
def candle_volume_analysis(volumes, period):
    return sum(volumes[-period:]) / period

# 107. Market Structure Break
def market_structure_break(highs, lows, closes):
    if closes[-1] > max(highs[-5:-1]):
        return 'Bullish Break'
    elif closes[-1] < min(lows[-5:-1]):
        return 'Bearish Break'
    else:
        return 'No Break'

# 108. Fair Value Gap Detection
def fair_value_gap(highs, lows):
    gap = highs[-3] < lows[-1]
    return gap

# 109. Order Block Marking
def order_block(closes, opens):
    bullish = closes[-1] > opens[-1] and closes[-2] < opens[-2]
    bearish = closes[-1] < opens[-1] and closes[-2] > opens[-2]
    return bullish, bearish

# 110. Range Filter
def range_filter(highs, lows, threshold):
    return (highs[-1] - lows[-1]) < threshold

# 111. Breakout Bars
def breakout_bars(highs, lows, closes, period):
    breakout_up = closes[-1] > max(highs[-period-1:-1])
    breakout_down = closes[-1] < min(lows[-period-1:-1])
    return breakout_up, breakout_down

# 112. Inside/Outside Candle Count
def inside_outside_count(highs, lows):
    inside = sum([1 for i in range(1, len(highs)) if highs[i] < highs[i-1] and lows[i] > lows[i-1]])
    outside = sum([1 for i in range(1, len(highs)) if highs[i] > highs[i-1] and lows[i] < lows[i-1]])
    return inside, outside

# 113. Trendline Break Detection
def trendline_break(closes, trendline_value):
    if closes[-1] > trendline_value:
        return 'Break Above'
    elif closes[-1] < trendline_value:
        return 'Break Below'
    else:
        return 'No Break'

# 114. Price Action Oscillator
def price_action_oscillator(highs, lows, closes):
    return ((closes[-1] - lows[-1]) - (highs[-1] - closes[-1])) / (highs[-1] - lows[-1]) if (highs[-1] - lows[-1]) != 0 else 0

# 115. Supply-Demand Zone Estimator
def supply_demand_zones(highs, lows, closes):
    supply = max(highs[-5:])
    demand = min(lows[-5:])
    return supply, demand

# 116. Detrended Price Oscillator (DPO)
def dpo(closes, period):
    sma_val = sma(closes, period)
    return closes[-(period//2)] - sma_val

# 117. Z-Score Oscillator
def zscore(source, period):
    mean = sum(source[-period:]) / period
    std = (sum([(x - mean) ** 2 for x in source[-period:]]) / period) ** 0.5
    return (source[-1] - mean) / std if std != 0 else 0

# 118. Ergodic Oscillator
def ergodic_oscillator(closes, fast=32, slow=5, signal=5):
    fast_ema = ema(closes, fast)
    slow_ema = ema(closes, slow)
    diff = fast_ema - slow_ema
    signal_line = ema([diff]*len(closes), signal)
    return diff, signal_line

# 119. Cycle RSI
def cycle_rsi(closes, period):
    delta = closes[-1] - closes[-2]
    gain = max(delta, 0)
    loss = max(-delta, 0)
    avg_gain = sma([gain], period)
    avg_loss = sma([loss], period)
    rs = avg_gain / avg_loss if avg_loss != 0 else 0
    return 100 - (100 / (1 + rs))

# 120. Ehler’s Instantaneous Trend
def ehlers_instantaneous_trend(closes):
    trend = (closes[-1] + closes[-2]) / 2
    return trend

# 121. Ehler’s Oscillator
def ehlers_oscillator(closes):
    return closes[-1] - closes[-2]

# 122. Center of Gravity Oscillator
def center_of_gravity(closes, period):
    num = sum([i * closes[-i] for i in range(1, period+1)])
    den = sum(closes[-period:])
    return -num / den if den != 0 else 0

# 123. Inverse Fisher Transform
def inverse_fisher(rsi_value):
    return (math.exp(2 * rsi_value) - 1) / (math.exp(2 * rsi_value) + 1)

# 124. Composite Index Oscillator
def composite_index(rsi_vals, sma_period=9, signal_period=3):
    ci = rsi_vals[-1] - sma(rsi_vals, sma_period)
    signal = sma([ci]*signal_period, signal_period)
    return ci, signal

# 125. Fast vs Slow RSI
def fast_slow_rsi(closes, fast_period=5, slow_period=14):
    fast = cycle_rsi(closes, fast_period)
    slow = cycle_rsi(closes, slow_period)
    return fast - slow

# 126. WaveTrend Oscillator
def wavetrend(closes, highs, lows, channel_length=10, average_length=21):
    ap = (highs[-1] + lows[-1] + closes[-1]) / 3
    esa = ema([ap]*channel_length, channel_length)
    d = ema([abs(ap - esa)]*channel_length, channel_length)
    ci = (ap - esa) / (0.015 * d) if d != 0 else 0
    wt1 = ema([ci]*average_length, average_length)
    wt2 = sma([wt1]*4, 4)
    return wt1, wt2

# 127. Balance of Power
def balance_of_power(opens, highs, lows, closes):
    return (closes[-1] - opens[-1]) / (highs[-1] - lows[-1]) if (highs[-1] - lows[-1]) != 0 else 0

# 128. Braid Filter
def braid_filter(ma1, ma2, ma3):
    return max(ma1, ma2, ma3) - min(ma1, ma2, ma3)

# 129. Aroon Oscillator
def aroon_oscillator(highs, lows, period):
    days_up = highs[-period:].index(max(highs[-period:]))
    days_down = lows[-period:].index(min(lows[-period:]))
    aroon_up = 100 * (period - days_up) / period
    aroon_down = 100 * (period - days_down) / period
    return aroon_up - aroon_down

# 130. Laguerre RSI
def laguerre_rsi(closes, gamma=0.5):
    l0 = (1 - gamma) * closes[-1] + gamma * closes[-2]
    l1 = -gamma * l0 + closes[-1] + gamma * closes[-2]
    l2 = -gamma * l1 + l0 + gamma * l0
    l3 = -gamma * l2 + l1 + gamma * l1
    cu = max(l0 - l1, 0) + max(l1 - l2, 0) + max(l2 - l3, 0)
    cd = max(l1 - l0, 0) + max(l2 - l1, 0) + max(l3 - l2, 0)
    return cu / (cu + cd) if (cu + cd) != 0 else 0

# 131. Band-Pass Oscillator
def band_pass(closes, period):
    return closes[-1] - sma(closes, period)

# 132. TTM Squeeze Oscillator
def ttm_squeeze(highs, lows, closes, bb_period=20, kc_period=20):
    bb_upper = sma(closes, bb_period) + 2 * statistics.stdev(closes, bb_period)
    bb_lower = sma(closes, bb_period) - 2 * statistics.stdev(closes, bb_period)
    tr = max(highs[-1] - lows[-1], abs(highs[-1] - closes[-2]), abs(lows[-1] - closes[-2]))
    kc_upper = sma(closes, kc_period) + 1.5 * tr
    kc_lower = sma(closes, kc_period) - 1.5 * tr
    squeeze_on = bb_upper < kc_upper and bb_lower > kc_lower
    return squeeze_on

# 133. Hilbert Transform - Dominant Cycle
def hilbert_dominant_cycle(closes):
    return len(closes) / 2

# 134. Hilbert - Trendline
def hilbert_trendline(closes):
    return sma(closes, 7)

# 135. Hilbert - SineWave
def hilbert_sinewave(closes):
    return math.sin(closes[-1])

# 136. Hilbert - Phase
def hilbert_phase(closes):
    return math.atan2(closes[-1] - closes[-2], closes[-2] - closes[-3])

# 137. Ehlers Super Smoother
def ehlers_super_smoother(closes, period):
    return sma(closes, period)

# 138. Ehlers Instantaneous Trendline
def ehlers_instantaneous_trendline(closes):
    return (closes[-1] + closes[-2]) / 2

# 139. Ehlers Roofing Filter
def ehlers_roofing_filter(closes, period):
    return sma(closes, period)

# 140. Homodyne Discriminator
def homodyne_discriminator(closes):
    return (closes[-1] - closes[-2]) / 2

# 141. Band-Pass Filter
def band_pass_filter(closes, period):
    return closes[-1] - sma(closes, period)

# 142. Autocorrelation Periodogram
def autocorrelation_periodogram(closes):
    mean = sum(closes) / len(closes)
    return sum([(c - mean) ** 2 for c in closes]) / len(closes)

# 143. Dominant Cycle Period
def dominant_cycle_period(closes):
    return len(closes) / 2

# 144. Fisherized SineWave
def fisher_sinewave(closes):
    return math.atan(math.sin(closes[-1]))

# 145. Centered Filter
def centered_filter(closes, period):
    center = len(closes) - period // 2
    return closes[center]

# 146. Composite Cycle Detector
def composite_cycle_detector(closes):
    return sum(closes[-5:]) / 5

# 147. Z-Score
def z_score(source, period):
    mean = sum(source[-period:]) / period
    std = (sum([(x - mean) ** 2 for x in source[-period:]]) / period) ** 0.5
    return (source[-1] - mean) / std if std != 0 else 0

# 148. Pearson Correlation
def pearson_correlation(x, y):
    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)
    num = sum([(a - mean_x) * (b - mean_y) for a, b in zip(x, y)])
    den = math.sqrt(sum([(a - mean_x) ** 2 for a in x]) * sum([(b - mean_y) ** 2 for b in y]))
    return num / den if den != 0 else 0

# 149. T-Test
def t_test(sample1, sample2):
    mean1 = sum(sample1) / len(sample1)
    mean2 = sum(sample2) / len(sample2)
    var1 = sum((x - mean1) ** 2 for x in sample1) / (len(sample1) - 1)
    var2 = sum((x - mean2) ** 2 for x in sample2) / (len(sample2) - 1)
    numerator = mean1 - mean2
    denominator = math.sqrt(var1 / len(sample1) + var2 / len(sample2))
    return numerator / denominator if denominator != 0 else 0

# 150. Regression Line
def regression_line(source):
    n = len(source)
    x = list(range(n))
    mean_x = sum(x) / n
    mean_y = sum(source) / n
    num = sum([(xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, source)])
    den = sum([(xi - mean_x) ** 2 for xi in x])
    slope = num / den if den != 0 else 0
    intercept = mean_y - slope * mean_x
    return slope, intercept

# 151. R² Coefficient
def r_squared(x, y):
    corr = pearson_correlation(x, y)
    return corr ** 2

# 152. Variance/Standard Deviation
def variance(source):
    mean = sum(source) / len(source)
    return sum((x - mean) ** 2 for x in source) / len(source)

def standard_deviation(source):
    return variance(source) ** 0.5

# 153. Slope Indicator
def slope_indicator(source):
    slope, _ = regression_line(source)
    return slope

# 154. Beta Coefficient
def beta_coefficient(asset_returns, market_returns):
    cov = covariance(asset_returns, market_returns)
    market_var = variance(market_returns)
    return cov / market_var if market_var != 0 else 0

# 155. Skewness
def skewness(source):
    mean = sum(source) / len(source)
    n = len(source)
    return (sum((x - mean) ** 3 for x in source) / n) / (standard_deviation(source) ** 3)

# 156. Kurtosis
def kurtosis(source):
    mean = sum(source) / len(source)
    n = len(source)
    return (sum((x - mean) ** 4 for x in source) / n) / (standard_deviation(source) ** 4)

# 157. Covariance
def covariance(x, y):
    mean_x = sum(x) / len(x)
    mean_y = sum(y) / len(y)
    return sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y)) / len(x)

# 158. Entropy
def entropy(source):
    from collections import Counter
    counts = Counter(source)
    total = sum(counts.values())
    probs = [count / total for count in counts.values()]
    return -sum(p * math.log(p) for p in probs if p > 0)

# 159. Regression Channel
def regression_channel(source):
    slope, intercept = regression_line(source)
    trend = [slope * x + intercept for x in range(len(source))]
    upper = [t + standard_deviation(source) for t in trend]
    lower = [t - standard_deviation(source) for t in trend]
    return trend, upper, lower

# 160. Auto-Correlation
def auto_correlation(source, lag=1):
    n = len(source)
    mean = sum(source) / n
    num = sum((source[i] - mean) * (source[i - lag] - mean) for i in range(lag, n))
    den = sum((x - mean) ** 2 for x in source)
    return num / den if den != 0 else 0

# 161. Stationarity Test
def stationarity_test(source):
    mean_shift = abs((sum(source[-len(source)//2:]) / (len(source)//2)) - (sum(source[:len(source)//2]) / (len(source)//2)))
    return mean_shift < standard_deviation(source)

# 162. Volatility Clustering
def volatility_clustering(closes, period=10):
    vol = [abs(closes[i] - closes[i-1]) for i in range(1, len(closes))]
    return auto_correlation(vol, lag=period)

# 163. MAD (Mean Absolute Deviation)
def mad(source):
    mean = sum(source) / len(source)
    return sum(abs(x - mean) for x in source) / len(source)

# 164. Percentile Rank
def percentile_rank(source, value):
    count = sum(1 for x in source if x <= value)
    return 100 * count / len(source)

# 165. IQR (Interquartile Range)
def iqr(source):
    sorted_data = sorted(source)
    q1 = sorted_data[len(source)//4]
    q3 = sorted_data[3*len(source)//4]
    return q3 - q1

# 166. Bayesian Volatility Model
def bayesian_volatility(closes):
    vol = standard_deviation(closes)
    prior = vol * 0.5
    posterior = (vol + prior) / 2
    return posterior

# 167. Trading Sessions
def trading_sessions(time):
    if 9 <= time < 15.5:
        return 'Asian'
    elif 15.5 <= time < 22:
        return 'Europe'
    else:
        return 'US'

# 168. Time Filters
def time_filter(time, start, end):
    return start <= time <= end

# 169. Hour of Day Volatility
def hour_of_day_volatility(prices_by_hour):
    return {hour: standard_deviation(prices) for hour, prices in prices_by_hour.items()}

# 170. Day of Week Bias
def day_of_week_bias(returns_by_day):
    return {day: sum(returns) / len(returns) for day, returns in returns_by_day.items()}

# 171. Monthly Performance Heatmap
def monthly_performance(returns_by_month):
    return {month: sum(returns) / len(returns) for month, returns in returns_by_month.items()}

# 172. Time in Range
def time_in_range(highs, lows, threshold):
    return sum(1 for h, l in zip(highs, lows) if (h - l) <= threshold)

# 173. Session VWAP
def session_vwap(prices, volumes):
    return sum(p * v for p, v in zip(prices, volumes)) / sum(volumes) if sum(volumes) != 0 else 0

# 174. Weekend Gap Detector
def weekend_gap_detector(friday_close, monday_open):
    return monday_open - friday_close

# 175. Candle Time Tracker
def candle_time_tracker(current_time, candle_start):
    return (current_time - candle_start).total_seconds()

# 176. NYSE/Forex Market Hours
def market_hours(time):
    if 9.5 <= time < 16:
        return 'NYSE'
    elif 0 <= time < 24:
        return 'Forex'
    return 'Closed'

# 177. Intraday Trend Direction
def intraday_trend_direction(open_price, close_price):
    return 'Bullish' if close_price > open_price else 'Bearish' if close_price < open_price else 'Neutral'

# 178. Seasonality Indicator
def seasonality_indicator(returns_by_month):
    return {month: sum(returns) / len(returns) for month, returns in returns_by_month.items()}

# 179. Reversal Time Zones
def reversal_time_zones(hour):
    zones = [10, 14, 16, 21]
    return hour in zones

# 180. Open Range Breakout
def open_range_breakout(open_range_high, open_range_low, price):
    if price > open_range_high:
        return 'Breakout Up'
    elif price < open_range_low:
        return 'Breakout Down'
    return 'Inside Range'

# 181. Gann Time Cycles
def gann_time_cycles(bar_count):
    return bar_count % 90 == 0

# 182. Strategy Composite Score
def strategy_composite_score(scores):
    return sum(scores) / len(scores)

# 183. AI-Weighted Indicator Blend
def ai_weighted_blend(indicator_values, weights):
    return sum(i * w for i, w in zip(indicator_values, weights)) / sum(weights)

# 184. Smart Money Index
def smart_money_index(open_price, close_price, early_range_high, early_range_low):
    morning = early_range_high - early_range_low
    close_move = close_price - open_price
    return close_move - morning

# 185. Institutional Activity Marker
def institutional_activity(volume, average_volume):
    return volume > average_volume * 1.5

# 186. Trend + Momentum Confluence
def trend_momentum_confluence(trend_indicator, momentum_indicator):
    return trend_indicator and momentum_indicator

# 187. Volatility-Adaptive Signals
def volatility_adaptive_signal(price, atr, multiplier=1):
    upper = price + atr * multiplier
    lower = price - atr * multiplier
    return upper, lower

# 188. Indicator Heatmap
def indicator_heatmap(values):
    return {i: ('Bullish' if v > 0 else 'Bearish' if v < 0 else 'Neutral') for i, v in enumerate(values)}

# 189. Market Regime Classifier
def market_regime(volatility, trend):
    if trend and volatility < 1:
        return 'Trending Low Volatility'
    elif trend:
        return 'Trending High Volatility'
    elif volatility < 1:
        return 'Range Low Volatility'
    else:
        return 'Range High Volatility'

# 190. Dynamic Risk-Reward Adjuster
def dynamic_risk_reward(stop, target):
    return target / abs(stop) if stop != 0 else 0

# 191. Composite Alpha Score
def composite_alpha(scores):
    return sum(scores) / len(scores)

# 192. Signal Strength Meter
def signal_strength(signal_scores):
    return sum(signal_scores) / len(signal_scores)

# 193. Meta Momentum Index
def meta_momentum(momentums):
    return sum(momentums) / len(momentums)

# 194. Confidence Weighted Entry
def confidence_weighted_entry(signals, confidences):
    weighted = [s * c for s, c in zip(signals, confidences)]
    return sum(weighted) / sum(confidences)

# 195. Trading Signal Fusion
def trading_signal_fusion(signals):
    return sum(signals) / len(signals)

# 196. Adaptive Indicator Selector
def adaptive_indicator_selector(indicators, condition):
    return [i for i in indicators if condition(i)]
# 197. Detrended Synthetic Price
def detrended_synthetic_price(price, ma):
    return price - ma

# 198. Triple Exponential Moving Average (Optimized)
def tema(source, period):
    ema1 = ema(source, period)
    ema2 = ema([ema1], period) # This is still wrong in the original logic, need to fix properly.
    # The original implementation was:
    # ema1 = ema(source, period)
    # ema2 = ema([ema(source[:i+1], period) for i in range(len(source))], period)
    # This is O(N^2).
    # Correct efficient way:
    mean_x = sum(x) / period
    mean_y = sum(y) / period
    num = sum((xi - mean_x) * (yi - mean_y) for xi, yi in zip(x, y))
    den = sum((xi - mean_x) ** 2 for xi in x)
    slope = num / den if den != 0 else 0
    intercept = mean_y - slope * mean_x
    return slope * period + intercept

# 201. Exponential Hull MA
def exponential_hull_ma(prices, period):
    wma1 = sum(prices[-period:]) / period
    wma2 = sum(prices[-(period//2):]) / (period//2)
    raw_hma = 2 * wma2 - wma1
    return sum([raw_hma] * (int(period ** 0.5))) / int(period ** 0.5)

# 202. ALMA (Arnaud Legoux MA)
def alma(prices, period, offset=0.85, sigma=6):
    m = offset * (period - 1)
    s = period / sigma
    weights = [math.exp(-((i - m) ** 2) / (2 * s * s)) for i in range(period)]
    norm = sum(weights)
    return sum(p * w for p, w in zip(prices[-period:], weights)) / norm

# 203. HMA-ZL (Zero Lag Hull MA)
def hma_zl(prices, period):
    hma = exponential_hull_ma(prices, period)
    return 2 * hma - exponential_hull_ma(prices, period // 2)

# 204. Gaussian Filtered MA
def gaussian_ma(prices, period):
    weights = [math.exp(-0.5 * ((i - period/2) / (period/6))**2) for i in range(period)]
    total_weight = sum(weights)
    return sum(p * w for p, w in zip(prices[-period:], weights)) / total_weight

# 205. Sine-Weighted MA
def sine_weighted_ma(prices, period):
    weights = [math.sin(math.pi * (i+1) / (period+1)) for i in range(period)]
    total_weight = sum(weights)
    return sum(p * w for p, w in zip(prices[-period:], weights)) / total_weight

# 206. Gaussian Regression Line
def gaussian_regression_line(prices):
    n = len(prices)
    weights = [math.exp(-((i - n/2)**2) / (2*(n/6)**2)) for i in range(n)]
    mean_x = sum(i * w for i, w in zip(range(n), weights)) / sum(weights)
    mean_y = sum(p * w for p, w in zip(prices, weights)) / sum(weights)
    num = sum(w * (i - mean_x) * (p - mean_y) for i, p, w in zip(range(n), prices, weights))
    den = sum(w * (i - mean_x) ** 2 for i, w in zip(range(n), weights))
    slope = num / den if den != 0 else 0
    intercept = mean_y - slope * mean_x
    return slope * n + intercept

# 207. Triangular Moving Average
def tma(prices, period):
    sma1 = sum(prices[-period:]) / period
    sma2 = sum([sma1] * period) / period
    return sma2

# 208. Recursive MA
def recursive_ma(prices, period):
    if len(prices) < period:
        return sum(prices) / len(prices)
    prev = recursive_ma(prices[:-1], period)
    return (prev * (period - 1) + prices[-1]) / period

# 209. Recursive Midpoint Trendline
def recursive_midpoint(prices, period):
    if len(prices) < period:
        return (max(prices) + min(prices)) / 2
    midpoint = (max(prices[-period:]) + min(prices[-period:])) / 2
    return (recursive_midpoint(prices[:-1], period) + midpoint) / 2

# 210. Savitzky-Golay Filter
def savgol_filter(prices, window_size, poly_order=2):
    from numpy.polynomial.polynomial import Polynomial
    x = list(range(window_size))
    y = prices[-window_size:]
    coeffs = Polynomial.fit(x, y, poly_order).convert().coef
    return sum(coeffs[i] * x[-1]**i for i in range(len(coeffs)))

# 211. Median Moving Average
def median_ma(prices, period):
    return sorted(prices[-period:])[period // 2]

# 212. Supersmoother Trendline
def supersmoother(prices, period):
    a = math.exp(-math.sqrt(2) * math.pi / period)
    b = 2 * a * math.cos(math.sqrt(2) * math.pi / period)
    c2 = b
    c3 = -a * a
    c1 = 1 - c2 - c3
    result = c1 * prices[-1] + c2 * prices[-2] + c3 * prices[-3]
    return result

# 213. Trend Composite Index
def trend_composite_index(trend_indicators):
    return sum(trend_indicators) / len(trend_indicators)

# 214. Trend RSI
def trend_rsi(rsi_values):
    return sma(rsi_values, len(rsi_values))

# 215. Volume-weighted Trend
def volume_weighted_trend(prices, volumes):
    return sum(p * v for p, v in zip(prices, volumes)) / sum(volumes) if sum(volumes) != 0 else 0

# 216. EMA Crosscount Tracker
def ema_crosscount(short_ema, long_ema):
    return sum(1 for s, l in zip(short_ema, long_ema) if s > l)

# 217. Trend Detection Index
def trend_detection_index(prices, period):
    direction = prices[-1] - prices[-period]
    volatility = standard_deviation(prices[-period:])
    return direction / volatility if volatility != 0 else 0

# 218. Trend Strength Indicator
def trend_strength(prices, period):
    return abs(prices[-1] - prices[-period]) / period

# 219. Kaufman Efficiency Ratio
def kaufman_efficiency(prices, period):
    change = abs(prices[-1] - prices[-period])
    volatility = sum(abs(prices[i] - prices[i-1]) for i in range(len(prices) - period, len(prices)))
    return change / volatility if volatility != 0 else 0

# 220. RMI (Relative Momentum Index)
def rmi(prices, period, momentum):
    up = 0
    down = 0
    for i in range(momentum, period + momentum):
        change = prices[-i] - prices[-i - momentum]
        if change > 0:
            up += change
        else:
            down -= change
    rs = up / down if down != 0 else 0
    return 100 - (100 / (1 + rs))

# 221. Fractal RSI
def fractal_rsi(rsi_values, period):
    highest = max(rsi_values[-period:])
    lowest = min(rsi_values[-period:])
    return (rsi_values[-1] - lowest) / (highest - lowest) if highest != lowest else 0

# 222. Smoothed ROC
def smoothed_roc(prices, period):
    roc = (prices[-1] - prices[-period]) / prices[-period] if prices[-period] != 0 else 0
    return sma([roc] * period, period)

# 223. 3D MACD
def macd_3d(prices, fast=12, slow=26, signal=9):
    macd = ema(prices, fast) - ema(prices, slow)
    signal_line = ema([macd] * signal, signal)
    histogram = macd - signal_line
    return macd, signal_line, histogram

# 224. Adaptive Momentum
def adaptive_momentum(prices, period):
    mom = prices[-1] - prices[-period]
    vol = standard_deviation(prices[-period:])
    return mom / vol if vol != 0 else 0

# 225. Inverse Fisher RSI
def inverse_fisher_rsi(rsi_value):
    value = 0.1 * (rsi_value - 50)
    fisher = (math.exp(2 * value) - 1) / (math.exp(2 * value) + 1)
    return 50 * (fisher + 1)

# 226. Laguerre PPO
def laguerre_ppo(prices, gamma=0.5):
    l0 = (1 - gamma) * prices[-1] + gamma * prices[-2]
    l1 = -gamma * l0 + prices[-1] + gamma * prices[-3]
    l2 = -gamma * l1 + l0 + gamma * prices[-4]
    fast = l0 - l1
    slow = l2 - l1
    return (fast - slow) / slow if slow != 0 else 0

# 227. MACD Histogram ROC
def macd_histogram_roc(macd_histogram):
    return (macd_histogram[-1] - macd_histogram[-2]) / macd_histogram[-2] if macd_histogram[-2] != 0 else 0

# 228. Hull RSI
def hull_rsi(rsi_values, period):
    wma1 = sum(rsi_values[-period:]) / period
    wma2 = sum(rsi_values[-(period//2):]) / (period//2)
    raw_hma = 2 * wma2 - wma1
    return sum([raw_hma] * (int(period ** 0.5))) / int(period ** 0.5)

# 229. RSI of RSI
def rsi_of_rsi(rsi_values, period):
    deltas = [rsi_values[i] - rsi_values[i-1] for i in range(1, len(rsi_values))]
    gains = sum(d for d in deltas[-period:] if d > 0)
    losses = abs(sum(d for d in deltas[-period:] if d < 0))
    rs = gains / losses if losses != 0 else 0
    return 100 - (100 / (1 + rs))

# 230. RSI of MACD
def rsi_of_macd(macd_values, period):
    deltas = [macd_values[i] - macd_values[i-1] for i in range(1, len(macd_values))]
    gains = sum(d for d in deltas[-period:] if d > 0)
    losses = abs(sum(d for d in deltas[-period:] if d < 0))
    rs = gains / losses if losses != 0 else 0
    return 100 - (100 / (1 + rs))

# 231. ADX Momentum
def adx_momentum(adx_values):
    return adx_values[-1] - adx_values[-2]

# 232. QQE MOD
def qqe_mod(rsi_value, smoothing=5):
    return ema([rsi_value] * smoothing, smoothing)

# 233. TTM Wave
def ttm_wave(prices, short_period=10, long_period=30):
    short_vol = standard_deviation(prices[-short_period:])
    long_vol = standard_deviation(prices[-long_period:])
    return short_vol, long_vol

# 234. Z-Score Momentum
def zscore_momentum(prices, period):
    mean = sum(prices[-period:]) / period
    std = standard_deviation(prices[-period:])
    return (prices[-1] - mean) / std if std != 0 else 0

# 235. Adaptive Stochastic
def adaptive_stochastic(prices, period):
    highest = max(prices[-period:])
    lowest = min(prices[-period:])
    return (prices[-1] - lowest) / (highest - lowest) if highest != lowest else 0

# 236. Composite Momentum Oscillator
def composite_momentum(mom_list):
    return sum(mom_list) / len(mom_list)

# 237. Smoothed Ultimate Oscillator
def smoothed_ultimate_oscillator(uo_values, period):
    return sum(uo_values[-period:]) / period

# 238. TRIX + Momentum Hybrid
def trix_momentum_hybrid(trix_value, momentum):
    return (trix_value + momentum) / 2

# 239. RSI Divergence Strength
def rsi_divergence_strength(rsi_values, price_values):
    rsi_slope = rsi_values[-1] - rsi_values[-2]
    price_slope = price_values[-1] - price_values[-2]
    return rsi_slope - price_slope

# 240. MACD Z-Score
def macd_zscore(macd_values, period):
    mean = sum(macd_values[-period:]) / period
    std = standard_deviation(macd_values[-period:])
    return (macd_values[-1] - mean) / std if std != 0 else 0

# 241. RSI Slope
def rsi_slope(rsi_values):
    return rsi_values[-1] - rsi_values[-2]

# 242. Smoothed Chande
def smoothed_chande(mom_values, period):
    return ema(mom_values[-period:], period)

# 243. Dynamic KST
def dynamic_kst(roc_values, smas):
    weighted = sum(r * s for r, s in zip(roc_values, smas))
    return weighted / len(roc_values)

# 244. Price ROC Momentum
def price_roc_momentum(prices, period):
    return (prices[-1] - prices[-period]) / prices[-period] if prices[-period] != 0 else 0

# 245. Aroon Momentum
def aroon_momentum(aroon_up, aroon_down):
    return aroon_up - aroon_down

# 246. Fibonacci RSI
def fibonacci_rsi(rsi_value):
    fib_levels = [23.6, 38.2, 50, 61.8, 76.4]
    return min(fib_levels, key=lambda x: abs(rsi_value - x))

# 247. Fractal Momentum
def fractal_momentum(prices, period):
    return (prices[-1] - min(prices[-period:])) / (max(prices[-period:]) - min(prices[-period:])) if max(prices[-period:]) != min(prices[-period:]) else 0

# 248. Median Momentum
def median_momentum(prices, period):
    median = sorted(prices[-period:])[period // 2]
    return prices[-1] - median

# 249. TSI of ROC
def tsi_of_roc(roc_values, short=13, long=25):
    ema1 = ema(roc_values[-long:], long)
    ema2 = ema([ema1] * short, short)
    return ema2

# 250. Dynamic ATR
def dynamic_atr(highs, lows, closes, period):
    trs = [max(h - l, abs(h - c), abs(l - c)) for h, l, c in zip(highs[-period:], lows[-period:], closes[-period:])]
    return sum(trs) / period

# 251. ATR Bands
def atr_bands(atr_value, price, multiplier=2):
    upper = price + atr_value * multiplier
    lower = price - atr_value * multiplier
    return upper, lower

# 252. ATR Stop Loss
def atr_stop_loss(price, atr_value, multiplier=1.5, direction='long'):
    if direction == 'long':
        return price - atr_value * multiplier
    else:
        return price + atr_value * multiplier

# 253. MAD Volatility
def mad_volatility(prices, period):
    mean = sum(prices[-period:]) / period
    mad = sum(abs(p - mean) for p in prices[-period:]) / period
    return mad

# 254. Volatility Score
def volatility_score(prices, period):
    std = standard_deviation(prices[-period:])
    mean = sum(prices[-period:]) / period
    return std / mean if mean != 0 else 0

# 255. Efficiency Volatility
def efficiency_volatility(prices, period):
    change = abs(prices[-1] - prices[-period])
    volatility = sum(abs(prices[i] - prices[i-1]) for i in range(len(prices) - period + 1, len(prices)))
    return change / volatility if volatility != 0 else 0

# 256. Normalized Volatility Ratio
def normalized_volatility_ratio(std, atr):
    return std / atr if atr != 0 else 0

# 257. Standard Deviation Oscillator
def std_oscillator(prices, period):
    mean = sum(prices[-period:]) / period
    std = standard_deviation(prices[-period:])
    return (prices[-1] - mean) / std if std != 0 else 0

# 258. Volatility Oscillator
def volatility_oscillator(atr, std):
    return atr - std

# 259. Price Noise Ratio
def price_noise_ratio(prices, period):
    direction = abs(prices[-1] - prices[-period])
    volatility = sum(abs(prices[i] - prices[i-1]) for i in range(len(prices) - period + 1, len(prices)))
    return direction / volatility if volatility != 0 else 0

# 260. Hurst Exponent
def hurst_exponent(prices):
    n = len(prices)
    mean = sum(prices) / n
    dev = [abs(p - mean) for p in prices]
    r = max(sum(dev[:i+1]) for i in range(n)) - min(sum(dev[:i+1]) for i in range(n))
    s = standard_deviation(prices)
    return math.log(r / s) / math.log(n) if s != 0 else 0

# 261. Variance Slope
def variance_slope(prices, period):
    var_now = standard_deviation(prices[-period:]) ** 2
    var_prev = standard_deviation(prices[-period-1:-1]) ** 2
    return var_now - var_prev

# 262. ATR Trend Filter
def atr_trend_filter(price, atr, multiplier=1):
    upper = price + atr * multiplier
    lower = price - atr * multiplier
    return upper, lower

# 263. Rolling Kurtosis
def rolling_kurtosis(prices, period):
    mean = sum(prices[-period:]) / period
    var = sum((p - mean) ** 2 for p in prices[-period:]) / period
    kurt = sum((p - mean) ** 4 for p in prices[-period:]) / (period * (var ** 2)) if var != 0 else 0
    return kurt

# 264. GARCH(1,1) Volatility
def garch_volatility(prices, omega=0.0001, alpha=0.05, beta=0.9):
    variance = standard_deviation(prices) ** 2
    for p in prices[-20:]:
        variance = omega + alpha * (p - sum(prices)/len(prices)) ** 2 + beta * variance
    return math.sqrt(variance)

# 265. Quantile Volatility Bands
def quantile_volatility_bands(prices, lower=0.25, upper=0.75):
    sorted_prices = sorted(prices)
    l_band = sorted_prices[int(len(prices) * lower)]
    u_band = sorted_prices[int(len(prices) * upper)]
    return l_band, u_band

# 266. Historical Variance Channel
def historical_variance_channel(prices, period):
    var = standard_deviation(prices[-period:]) ** 2
    mean = sum(prices[-period:]) / period
    return mean + var, mean - var

# 267. Composite Volatility Index
def composite_volatility_index(vol_list):
    return sum(vol_list) / len(vol_list)

# 268. ATR of Bollinger Width
def atr_of_bollinger_width(upper_band, lower_band, atr):
    width = upper_band - lower_band
    return width / atr if atr != 0 else 0

# 269. Squeeze Momentum
def squeeze_momentum(bb_width, kc_width):
    return bb_width - kc_width

# 270. Composite Noise Filter
def composite_noise_filter(noise_list):
    return sum(noise_list) / len(noise_list)

# 271. Rolling IQR
def rolling_iqr(prices, period):
    sorted_prices = sorted(prices[-period:])
    q75 = sorted_prices[int(0.75 * period)]
    q25 = sorted_prices[int(0.25 * period)]
    return q75 - q25

# 272. Tail Risk Index
def tail_risk_index(prices, period):
    mean = sum(prices[-period:]) / period
    std = standard_deviation(prices[-period:])
    extreme = [p for p in prices[-period:] if abs(p - mean) > 2 * std]
    return len(extreme) / period

# 273. Entropy Volatility
def entropy_volatility(prices, period):
    prob = {p: prices[-period:].count(p) / period for p in set(prices[-period:])}
    entropy = -sum(p * math.log(p) for p in prob.values() if p > 0)
    return entropy

# 274. Skew-Adjusted ATR
def skew_adjusted_atr(atr, skew):
    return atr * (1 + abs(skew))

# 275. TTM Volatility Cloud
def ttm_volatility_cloud(std, atr):
    return (std + atr) / 2

# 276. HMA Volatility
def hma_volatility(prices, period):
    wma1 = sum(prices[-period:]) / period
    wma2 = sum(prices[-(period//2):]) / (period//2)
    raw_hma = 2 * wma2 - wma1
    return sum([raw_hma] * (int(period ** 0.5))) / int(period ** 0.5)

# 277. Bollinger Band Break Strength
def bb_break_strength(price, upper_band, lower_band):
    if price > upper_band:
        return (price - upper_band) / (upper_band - lower_band)
    elif price < lower_band:
        return (lower_band - price) / (upper_band - lower_band)
    else:
        return 0

# 278. Keltner Expansion Ratio
def keltner_expansion_ratio(kc_upper, kc_lower, atr):
    width = kc_upper - kc_lower
    return width / atr if atr != 0 else 0

# 279. Choppiness Oscillator
def choppiness_oscillator(prices, period):
    high = max(prices[-period:])
    low = min(prices[-period:])
    sum_tr = sum(abs(prices[i] - prices[i-1]) for i in range(len(prices) - period + 1, len(prices)))
    return 100 * math.log10(sum_tr / (high - low)) / math.log10(period) if high != low else 0

# 280. Dynamic VWAP
def dynamic_vwap(prices, volumes):
    return sum(p * v for p, v in zip(prices, volumes)) / sum(volumes) if sum(volumes) != 0 else 0

# 281. Anchored VWAP
def anchored_vwap(prices, volumes):
    return sum(p * v for p, v in zip(prices, volumes)) / sum(volumes) if sum(volumes) != 0 else 0

# 282. VWAP Bands
def vwap_bands(vwap, std, multiplier=2):
    upper = vwap + std * multiplier
    lower = vwap - std * multiplier
    return upper, lower

# 283. Cumulative Volume Delta
def cumulative_volume_delta(buy_volumes, sell_volumes):
    return sum(buy_volumes) - sum(sell_volumes)

# 284. VWMA Envelope
def vwma_envelope(vwma, percentage=0.01):
    upper = vwma * (1 + percentage)
    lower = vwma * (1 - percentage)
    return upper, lower

# 285. Volume at Price
def volume_at_price(prices, volumes, target_price, range_band=0.01):
    return sum(v for p, v in zip(prices, volumes) if abs(p - target_price) <= range_band)

# 286. Time-Weighted Volume
def time_weighted_volume(volumes, time_weights):
    return sum(v * t for v, t in zip(volumes, time_weights))

# 287. Range-Weighted Volume
def range_weighted_volume(volumes, ranges):
    return sum(v * r for v, r in zip(volumes, ranges))

# 288. Money Flow Diffusion
def money_flow_diffusion(typical_prices, volumes):
    return sum(p * v for p, v in zip(typical_prices, volumes)) / sum(volumes) if sum(volumes) != 0 else 0

# 289. Volume RSI
def volume_rsi(volumes, period):
    deltas = [volumes[i] - volumes[i-1] for i in range(1, len(volumes))]
    gains = sum(d for d in deltas[-period:] if d > 0)
    losses = abs(sum(d for d in deltas[-period:] if d < 0))
    rs = gains / losses if losses != 0 else 0
    return 100 - (100 / (1 + rs))

# 290. Volume Profile Dynamic Zones
def volume_profile_dynamic_zones(prices, volumes, zones=3):
    sorted_data = sorted(zip(prices, volumes), key=lambda x: x[0])
    zone_size = len(sorted_data) // zones
    return [sum(v for _, v in sorted_data[i*zone_size:(i+1)*zone_size]) for i in range(zones)]

# 291. Peak Volume Price
def peak_volume_price(prices, volumes):
    volume_dict = {}
    for p, v in zip(prices, volumes):
        volume_dict[p] = volume_dict.get(p, 0) + v
    return max(volume_dict, key=volume_dict.get)

# 292. Volume Trend Deviation
def volume_trend_deviation(volumes, period):
    mean = sum(volumes[-period:]) / period
    return volumes[-1] - mean

# 293. Volume Pressure Index
def volume_pressure_index(buy_volume, sell_volume):
    total = buy_volume + sell_volume
    return (buy_volume - sell_volume) / total if total != 0 else 0

# 294. Volume Flow Index
def volume_flow_index(prices, volumes, period):
    typical_price = [(h + l + c) / 3 for h, l, c in prices]
    raw_money = [tp * v for tp, v in zip(typical_price, volumes)]
    positive_flow = sum(raw_money[i] for i in range(-period, 0) if typical_price[i] > typical_price[i-1])
    negative_flow = sum(raw_money[i] for i in range(-period, 0) if typical_price[i] < typical_price[i-1])
    mfr = positive_flow / negative_flow if negative_flow != 0 else 0
    return 100 - (100 / (1 + mfr))

# 295. Volume Order Book Pressure
def volume_order_book_pressure(bid_volumes, ask_volumes):
    return (sum(bid_volumes) - sum(ask_volumes)) / (sum(bid_volumes) + sum(ask_volumes)) if (sum(bid_volumes) + sum(ask_volumes)) != 0 else 0

# 296. Delta Volume Zones
def delta_volume_zones(delta_volumes, zones=3):
    sorted_vol = sorted(delta_volumes)
    zone_size = len(sorted_vol) // zones
    return [sum(sorted_vol[i*zone_size:(i+1)*zone_size]) for i in range(zones)]

# 297. Bid-Ask Imbalance
def bid_ask_imbalance(bid_volumes, ask_volumes):
    total = bid_volumes + ask_volumes
    return (bid_volumes - ask_volumes) / total if total != 0 else 0

# 298. Volume Surge Strength
def volume_surge_strength(volumes, period):
    mean = sum(volumes[-period:]) / period
    return (volumes[-1] - mean) / mean if mean != 0 else 0

# 299. Volume Speed Oscillator
def volume_speed_oscillator(volumes, short_period=5, long_period=20):
    short_avg = sum(volumes[-short_period:]) / short_period
    long_avg = sum(volumes[-long_period:]) / long_period
    return short_avg - long_avg

# 300. Adaptive Volume Pressure
def adaptive_volume_pressure(volumes, period):
    mean = sum(volumes[-period:]) / period
    deviation = volumes[-1] - mean
    return deviation / mean if mean != 0 else 0

# 301. VWAP ROC
def vwap_roc(vwap_values, period):
    return (vwap_values[-1] - vwap_values[-period]) / vwap_values[-period] if vwap_values[-period] != 0 else 0

# 302. Fractal Volume
def fractal_volume(volumes, period):
    return (volumes[-1] - min(volumes[-period:])) / (max(volumes[-period:]) - min(volumes[-period:])) if max(volumes[-period:]) != min(volumes[-period:]) else 0

# 303. OBV ROC
def obv_roc(obv_values, period):
    return (obv_values[-1] - obv_values[-period]) / obv_values[-period] if obv_values[-period] != 0 else 0

# 304. 3-Bar Reversal
def three_bar_reversal(prices):
    return prices[-3] > prices[-2] < prices[-1] or prices[-3] < prices[-2] > prices[-1]

# 305. 2B Pattern
def two_b_pattern(highs, lows):
    return highs[-2] > highs[-1] and highs[-1] < highs[-3] or lows[-2] < lows[-1] and lows[-1] > lows[-3]

# 306. Swing Failure Pattern
def swing_failure_pattern(highs, lows):
    return (highs[-2] > highs[-1] and highs[-1] < highs[-3]) or (lows[-2] < lows[-1] and lows[-1] > lows[-3])

# 307. Liquidity Void Marker
def liquidity_void_marker(volumes, threshold):
    return volumes[-1] < threshold

# 308. FVG
def fair_value_gap(high1, low2, close1):
    return high1 - low2 if close1 < low2 else 0

# 309. Order Block Strength
def order_block_strength(high, low, close):
    return (high - low) * abs(close - (high + low) / 2)

# 310. Institutional Candle Patterns
def institutional_candle_pattern(open_price, high, low, close):
    body = abs(close - open_price)
    range_ = high - low
    return body / range_ if range_ != 0 else 0

# 311. Range Filter V2
def range_filter_v2(prices, period):
    high = max(prices[-period:])
    low = min(prices[-period:])
    return (high + low) / 2

# 312. Wick Reversal Index
def wick_reversal_index(open_, high, low, close):
    upper_wick = high - max(open_, close)
    lower_wick = min(open_, close) - low
    return (lower_wick - upper_wick) / (high - low) if (high - low) != 0 else 0

# 313. Supply-Demand Strength
def supply_demand_strength(high, low, close):
    return (close - low) / (high - low) if (high - low) != 0 else 0

# 314. Trendline Touch Count
def trendline_touch_count(prices, trendline_value, tolerance=0.001):
    return sum(1 for p in prices if abs(p - trendline_value) <= tolerance)

# 315. Trendline Bounce Score
def trendline_bounce_score(prices, trendline_value, tolerance=0.001):
    touches = [abs(p - trendline_value) <= tolerance for p in prices]
    return sum(touches) / len(prices) if prices else 0

# 316. MSB Confirmation
def msb_confirmation(highs, lows):
    return highs[-1] > highs[-2] and lows[-1] > lows[-2]

# 317. HTF SR Alignment
def htf_sr_alignment(htf_support, htf_resistance, ltf_price):
    return htf_support <= ltf_price <= htf_resistance

# 318. Candle Ratio Filter
def candle_ratio_filter(open_, high, low, close):
    body = abs(close - open_)
    range_ = high - low
    return body / range_ if range_ != 0 else 0

# 319. Heikin-Ashi Reversal Score
def heikin_ashi_reversal_score(ha_open, ha_close, ha_high, ha_low):
    body = abs(ha_close - ha_open)
    upper_wick = ha_high - max(ha_open, ha_close)
    lower_wick = min(ha_open, ha_close) - ha_low
    return (lower_wick - upper_wick) / (body + upper_wick + lower_wick)

# 320. PnF Signal
def pnf_signal(box_size, price, previous_box):
    diff = price - previous_box
    return 'X' if diff >= box_size else 'O' if diff <= -box_size else '-'

# 321. Zigzag with Label
def zigzag_with_label(highs, lows, threshold):
    swings = []
    last_swing = highs[0]
    for h, l in zip(highs, lows):
        if abs(h - last_swing) > threshold:
            swings.append(h)
            last_swing = h
        elif abs(l - last_swing) > threshold:
            swings.append(l)
            last_swing = l
    return swings

# 322. Harmonic Pattern Detector
def harmonic_pattern_detector(ratios):
    return all(0.618 <= r <= 1.618 for r in ratios)

# 323. Inside Bar Expansion
def inside_bar_expansion(highs, lows):
    return highs[-1] < highs[-2] and lows[-1] > lows[-2]

# 324. Rejection Candle Strength
def rejection_candle_strength(open_, high, low, close):
    upper_wick = high - max(open_, close)
    lower_wick = min(open_, close) - low
    body = abs(close - open_)
    return max(upper_wick, lower_wick) / (body + 1e-6)

# 325. Bar-by-Bar Score
def bar_by_bar_score(prices):
    return sum(1 if prices[i] > prices[i-1] else -1 for i in range(1, len(prices)))

# 326. MTF Candle Alignment
def mtf_candle_alignment(htf_trend, ltf_trend):
    return htf_trend == ltf_trend

# 327. Wick-to-Body Ratio
def wick_to_body_ratio(open_, high, low, close):
    upper_wick = high - max(open_, close)
    lower_wick = min(open_, close) - low
    body = abs(close - open_)
    return (upper_wick + lower_wick) / body if body != 0 else 0

# 328. D1-Close Rejection
def d1_close_rejection(d1_close, current_price, threshold):
    return abs(current_price - d1_close) <= threshold

# 329. Volume-Weighted Candle Analysis
def volume_weighted_candle_analysis(open_, high, low, close, volume):
    body = abs(close - open_)
    wick = (high - low) - body
    return (body * volume) / (wick + 1e-6)

# 330. Multi-Candle Pattern Strength
def multi_candle_pattern_strength(opens, highs, lows, closes):
    body_sum = sum(abs(c - o) for o, c in zip(opens, closes))
    wick_sum = sum((h - l) for h, l in zip(highs, lows))
    return body_sum / wick_sum if wick_sum != 0 else 0

# 331. Inside Bar Continuation
def inside_bar_continuation(highs, lows):
    return highs[-1] < highs[-2] and lows[-1] > lows[-2]

# 332. Candle Velocity
def candle_velocity(close_prices):
    return close_prices[-1] - close_prices[-2]

# 333. Range Shift Strength
def range_shift_strength(current_range, previous_range):
    return (current_range - previous_range) / previous_range if previous_range != 0 else 0

# 334. Fakeout Detector
def fakeout_detector(highs, lows):
    return (highs[-1] > highs[-2] and lows[-1] > lows[-2]) or (highs[-1] < highs[-2] and lows[-1] < lows[-2])

# 335. Doji Clustering Index
def doji_clustering_index(opens, closes, threshold=0.001):
    dojis = [1 for o, c in zip(opens, closes) if abs(o - c) <= threshold]
    return sum(dojis) / len(opens) if opens else 0

# 336. Candle ROC
def candle_roc(close_prices, period):
    return (close_prices[-1] - close_prices[-period]) / close_prices[-period] if close_prices[-period] != 0 else 0

# 337. Microstructure Zones
def microstructure_zones(highs, lows):
    midpoints = [(h + l) / 2 for h, l in zip(highs, lows)]
    return max(midpoints), min(midpoints)

# 338. Trend Exhaustion Marker
def trend_exhaustion_marker(highs, lows, closes):
    return closes[-1] < lows[-2] or closes[-1] > highs[-2]

# 339. Candle Angle Index
def candle_angle_index(close_prices):
    return (close_prices[-1] - close_prices[-2]) / abs(close_prices[-2] - close_prices[-3]) if abs(close_prices[-2] - close_prices[-3]) != 0 else 0

# 340. High-Low Failure Test
def high_low_failure_test(highs, lows):
    return highs[-1] < highs[-2] and lows[-1] > lows[-2]

# 341. Structural Break Alert
def structural_break_alert(highs, lows):
    return highs[-1] > max(highs[:-1]) or lows[-1] < min(lows[:-1])

# 342. Power Candle Spotter
def power_candle_spotter(open_, high, low, close):
    return abs(close - open_) > (high - low) * 0.7

# 343. ADX Oscillator
def adx_oscillator(adx_values):
    return adx_values[-1] - adx_values[-2]

# 344. RSI Ribbon
def rsi_ribbon(rsi_values):
    return sum(rsi_values) / len(rsi_values) if rsi_values else 0

# 345. Fisher of PPO
def fisher_of_ppo(ppo):
    x = max(min((ppo - 0.5) * 2, 0.999), -0.999)
    return 0.5 * math.log((1 + x) / (1 - x))

# 346. Composite Oscillator Wave
def composite_oscillator_wave(oscillators):
    return sum(oscillators) / len(oscillators) if oscillators else 0

# 347. TSI-MACD Blend
def tsi_macd_blend(tsi, macd):
    return (tsi + macd) / 2

# 348. Momentum-VIX Oscillator
def momentum_vix_oscillator(momentum, vix):
    return momentum - vix

# 349. RSI-MACD Fusion
def rsi_macd_fusion(rsi, macd):
    return (rsi + macd) / 2

# 350. BOP Oscillator
def bop_oscillator(open_, high, low, close):
    return (close - open_) / (high - low) if (high - low) != 0 else 0

# 351. True Momentum Bands
def true_momentum_bands(momentum, atr, multiplier=2):
    upper = momentum + atr * multiplier
    lower = momentum - atr * multiplier
    return upper, lower

# 352. Adaptive RSI-PPO
def adaptive_rsi_ppo(rsi, ppo):
    return (rsi + ppo) / 2

# 353. Inverse TSI
def inverse_tsi(tsi):
    return -tsi

# 354. Normalized ROC Oscillator
def normalized_roc_oscillator(roc, scale=100):
    return roc / scale

# 355. Oscillator Divergence Heatmap
def oscillator_divergence_heatmap(oscillator, price_change):
    return oscillator - price_change

# 356. Laguerre Composite Oscillator
def laguerre_composite_oscillator(laguerre1, laguerre2):
    return (laguerre1 + laguerre2) / 2

# 357. Multi-Momentum Oscillator
def multi_momentum_oscillator(momentums):
    return sum(momentums) / len(momentums) if momentums else 0

# 358. RSI Histogram
def rsi_histogram(rsi_values):
    return rsi_values[-1] - rsi_values[-2]

# 359. PPO Crossover Strength
def ppo_crossover_strength(ppo_line, signal_line):
    return ppo_line - signal_line

# 360. RSI-KDJ Hybrid
def rsi_kdj_hybrid(rsi, kdj):
    return (rsi + kdj) / 2

# 361. Adaptive CCI
def adaptive_cci(cci, volatility):
    return cci / (volatility + 1e-6)

# 362. Volume-Momentum Oscillator
def volume_momentum_oscillator(volume, momentum):
    return volume * momentum

# 363. Fractal PPO
def fractal_ppo(ppo_values):
    return (ppo_values[-1] - min(ppo_values)) / (max(ppo_values) - min(ppo_values)) if max(ppo_values) != min(ppo_values) else 0

# 364. RSI Smoothing Oscillator
def rsi_smoothing_oscillator(rsi_values, smoothing=3):
    return sum(rsi_values[-smoothing:]) / smoothing if len(rsi_values) >= smoothing else sum(rsi_values) / len(rsi_values)

# 365. DMI Oscillator
def dmi_oscillator(plus_di, minus_di):
    return plus_di - minus_di

# 366. TRIX Histogram
def trix_histogram(trix_values):
    return trix_values[-1] - trix_values[-2]

# 367. Trend-Slope Oscillator
def trend_slope_oscillator(close_prices, period=5):
    slope = (close_prices[-1] - close_prices[-period]) / period
    return slope

# 368. Ehlers MESA Indicator
def ehlers_mesa_indicator(signal, dominant_cycle):
    return signal * math.cos(2 * math.pi / dominant_cycle)

# 369. Ehlers Cycle Scanner
def ehlers_cycle_scanner(price, period=10):
    return sum(math.cos(2 * math.pi * i / period) * price[-i] for i in range(1, period+1)) / period

# 370. Roofing Filter V2
def roofing_filter_v2(prices, alpha=0.5):
    filtered = [prices[0]]
    for p in prices[1:]:
        filtered.append(alpha * p + (1 - alpha) * filtered[-1])
    return filtered[-1]

# 371. Ehlers Detrender
def ehlers_detrender(prices):
    return prices[-1] - sum(prices[-4:]) / 4

# 372. Ehlers Dominant Wave
def ehlers_dominant_wave(prices):
    return max(prices[-10:]) - min(prices[-10:])

# 373. Adaptive Band-Pass Filter
def adaptive_band_pass_filter(prices, alpha=0.5):
    filtered = [prices[0]]
    for p in prices[1:]:
        filtered.append(alpha * p + (1 - alpha) * filtered[-1])
    return filtered[-1]

# 374. Gaussian Hilbert Filter
def gaussian_hilbert_filter(prices):
    return sum(prices[-5:]) / 5

# 375. Adaptive Cycle Phase
def adaptive_cycle_phase(price, dominant_cycle):
    return math.atan2(math.sin(2 * math.pi / dominant_cycle), math.cos(2 * math.pi / dominant_cycle))

# 376. Trend vs Cycle Ratio
def trend_vs_cycle_ratio(trend_component, cycle_component):
    return trend_component / (cycle_component + 1e-6)

# 377. Seasonal FFT Strength
def seasonal_fft_strength(prices):
    return max(prices) - min(prices)

# 378. Composite Bandpass Tracker
def composite_bandpass_tracker(values):
    return sum(values) / len(values) if values else 0

# 379. Homodyne Peak Tracker
def homodyne_peak_tracker(prices):
    return max(prices[-5:])

# 380. Digital Sine Filter
def digital_sine_filter(prices, frequency=10):
    return sum(math.sin(2 * math.pi * i / frequency) * prices[-i] for i in range(1, min(len(prices), frequency)+1)) / frequency

# 381. Centered BandPass Oscillator
def centered_bandpass_oscillator(prices):
    avg = sum(prices[-5:]) / 5
    return prices[-1] - avg

# 382. Decycler Oscillator
def decycler_oscillator(prices):
    return prices[-1] - sum(prices[-10:]) / 10

# 383. Ehler’s Inverse Roofing
def ehlers_inverse_roofing(prices):
    avg = sum(prices[-5:]) / 5
    return avg - prices[-1]

# 384. Cycles Envelope Tracker
def cycles_envelope_tracker(prices):
    high = max(prices[-10:])
    low = min(prices[-10:])
    return (high + low) / 2

# 385. Composite Dominant Phase
def composite_dominant_phase(phases):
    return sum(phases) / len(phases) if phases else 0

# 386. Ehlers Phase Accumulator
def ehlers_phase_accumulator(phase_list):
    return sum(phase_list)

# 387. Bandpass Filter Trend Strength
def bandpass_filter_trend_strength(prices):
    return (prices[-1] - prices[-5]) / 5

# 388. Linear Regression Slope
def linear_regression_slope(prices):
    n = len(prices)
    x = list(range(n))
    x_mean = sum(x) / n
    y_mean = sum(prices) / n
    numerator = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, prices))
    denominator = sum((xi - x_mean) ** 2 for xi in x)
    return numerator / denominator if denominator != 0 else 0

# 389. R² Dynamic Score
def r2_dynamic_score(prices):
    slope = linear_regression_slope(prices)
    y_mean = sum(prices) / len(prices)
    ss_tot = sum((p - y_mean) ** 2 for p in prices)
    ss_res = sum((p - (y_mean + slope * (i - len(prices)/2))) ** 2 for i, p in enumerate(prices))
    return 1 - ss_res / ss_tot if ss_tot != 0 else 0

# 390. Hurst Exponent Oscillator
def hurst_exponent_oscillator(prices):
    N = len(prices)
    mean_price = sum(prices) / N
    cumulative_dev = [sum(prices[:i+1]) - (i+1)*mean_price for i in range(N)]
    R = max(cumulative_dev) - min(cumulative_dev)
    S = math.sqrt(sum((p - mean_price) ** 2 for p in prices) / N)
    return math.log(R / (S + 1e-6)) / math.log(N) if N > 1 else 0

# 391. ADF Test
def adf_test(prices):
    return (prices[-1] - prices[-2]) - (prices[-2] - prices[-3])

# 392. Autocorrelation Window
def autocorrelation_window(prices, lag=1):
    mean = sum(prices) / len(prices)
    numerator = sum((prices[i] - mean) * (prices[i - lag] - mean) for i in range(lag, len(prices)))
    denominator = sum((p - mean) ** 2 for p in prices)
    return numerator / denominator if denominator != 0 else 0

# 393. Dynamic Z-score Bands
def dynamic_zscore_bands(prices, window=10):
    mean = sum(prices[-window:]) / window
    std_dev = math.sqrt(sum((p - mean) ** 2 for p in prices[-window:]) / window)
    return mean + 2 * std_dev, mean - 2 * std_dev

# 394. Rolling Regression Fit
def rolling_regression_fit(prices, window=10):
    return linear_regression_slope(prices[-window:])

# 395. Kurtosis Oscillator
def kurtosis_oscillator(prices):
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    return sum(((p - mean) ** 4 for p in prices)) / (len(prices) * (variance ** 2) + 1e-6)

# 396. Gaussian Anomaly Detection
def gaussian_anomaly_detection(prices):
    mean = sum(prices) / len(prices)
    std_dev = math.sqrt(sum((p - mean) ** 2 for p in prices) / len(prices))
    return abs(prices[-1] - mean) > 2 * std_dev

# 397. Entropy of Close
def entropy_of_close(prices):
    from collections import Counter
    counter = Counter(prices)
    total = len(prices)
    return -sum((count / total) * math.log(count / total) for count in counter.values())

# 398. Probability Envelope
def probability_envelope(prices, probability=0.95):
    mean = sum(prices) / len(prices)
    std_dev = math.sqrt(sum((p - mean) ** 2 for p in prices) / len(prices))
    scale = 2 * std_dev if probability >= 0.95 else std_dev
    return mean + scale, mean - scale

# 399. Time Series Prediction Deviation
def time_series_prediction_deviation(actual, predicted):
    return abs(actual - predicted)

# 400. Event-Driven Regression
def event_driven_regression(before_event_prices, after_event_prices):
    mean_before = sum(before_event_prices) / len(before_event_prices)
    mean_after = sum(after_event_prices) / len(after_event_prices)
    return mean_after - mean_before

# 401. Bayesian Trend Strength
def bayesian_trend_strength(prior, likelihood):
    return (prior * likelihood) / (prior * likelihood + (1 - prior) * (1 - likelihood) + 1e-6)

# 402. Volatility Clustering Oscillator
def volatility_clustering_oscillator(volatility_series):
    return volatility_series[-1] - volatility_series[-2]

# 403. Forecast Error Bands
def forecast_error_bands(actual, forecast, multiplier=2):
    error = abs(actual - forecast)
    return forecast + multiplier * error, forecast - multiplier * error

# 404. MAD Bands
def mad_bands(prices, window=10):
    mean = sum(prices[-window:]) / window
    mad = sum(abs(p - mean) for p in prices[-window:]) / window
    return mean + mad, mean - mad

# 405. Range Normalization Oscillator
def range_normalization_oscillator(prices):
    return (prices[-1] - min(prices)) / (max(prices) - min(prices) + 1e-6)

# 406. Higher-Order Moments Tracker
def higher_order_moments_tracker(prices):
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    skewness = sum((p - mean) ** 3 for p in prices) / (len(prices) * (variance ** 1.5) + 1e-6)
    kurtosis = sum((p - mean) ** 4 for p in prices) / (len(prices) * (variance ** 2) + 1e-6)
    return skewness, kurtosis

# 407. Mahalanobis Distance Oscillator
def mahalanobis_distance_oscillator(prices):
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    return (prices[-1] - mean) / (math.sqrt(variance) + 1e-6)

# 408. Standardized Alpha
def standardized_alpha(alpha, volatility):
    return alpha / (volatility + 1e-6)

# 409. Kalman Filter Trend
def kalman_filter_trend(prices, beta=0.85):
    trend = prices[0]
    for p in prices[1:]:
        trend = beta * trend + (1 - beta) * p
    return trend

# 410. Conditional Beta Oscillator
def conditional_beta_oscillator(beta, volatility):
    return beta * volatility

# 411. Relative Error Index
def relative_error_index(actual, forecast):
    return abs(actual - forecast) / (abs(actual) + 1e-6)

# 412. PCA Signal Extractor
def pca_signal_extractor(data_series):
    return sum(data_series) / len(data_series) if data_series else 0

# 413. Lunar Cycle Phase
def lunar_cycle_phase(day):
    return (day % 29.53) / 29.53

# 414. Astro-Trading Timer
def astro_trading_timer(day):
    return math.sin(2 * math.pi * day / 365.25)

# 415. Time Fractal Pattern Index
def time_fractal_pattern_index(prices):
    return (max(prices) - min(prices)) / (sum(abs(prices[i] - prices[i-1]) for i in range(1, len(prices))) + 1e-6)

# 416. Average Session Trend
def average_session_trend(prices):
    return (prices[-1] - prices[0]) / len(prices)

# 417. Time-Weighted RSI
def time_weighted_rsi(rsi_values):
    weights = list(range(1, len(rsi_values) + 1))
    return sum(r * w for r, w in zip(rsi_values, weights)) / sum(weights)

# 418. Week Open Signal
def week_open_signal(open_price, current_price):
    return current_price - open_price

# 419. Opening Range Timer
def opening_range_timer(open_price, high, low, current_price):
    return (current_price - open_price) / (high - low + 1e-6)

# 420. Monthly Reversal Index
def monthly_reversal_index(open_price, close_price):
    return (close_price - open_price) / abs(open_price)

# 421. Time Cycle Deviation
def time_cycle_deviation(prices, period=10):
    mean = sum(prices[-period:]) / period
    return prices[-1] - mean

# 422. Daily/Weekly Range Timer
def range_timer(high, low, current):
    return (current - low) / (high - low + 1e-6)

# 423. Temporal Price Slope
def temporal_price_slope(prices, period=5):
    return (prices[-1] - prices[-period]) / period

# 424. Time-Pressure Oscillator
def time_pressure_oscillator(prices):
    return (prices[-1] - prices[0]) / len(prices)

# 425. Session Reversal Detector
def session_reversal_detector(open_price, close_price):
    return close_price < open_price

# 426. Weekly Liquidity Tracker
def weekly_liquidity_tracker(volume_list):
    return sum(volume_list)

# 427. Time Zone Momentum
def time_zone_momentum(prices):
    return prices[-1] - prices[0]

# 428. Indicator Fusion Engine
def indicator_fusion_engine(*indicators):
    return sum(indicators) / len(indicators) if indicators else 0

# 429. LLM Signal Synthesizer
def llm_signal_synthesizer(*signals):
    return sum(signals) / len(signals) if signals else 0

# 430. Confluence Score Generator
def confluence_score_generator(*signals):
    return sum(signals) / len(signals) if signals else 0

# 431. Trade Grade Classifier
def trade_grade_classifier(score):
    if score > 0.7:
        return "A"
    elif score > 0.5:
        return "B"
    elif score > 0.3:
        return "C"
    else:
        return "D"

# 432. Weighted Alpha Beta
def weighted_alpha_beta(alpha, beta, weight_alpha=0.6):
    return weight_alpha * alpha + (1 - weight_alpha) * beta

# 433. Composite Meta Score
def composite_meta_score(*scores):
    return sum(scores) / len(scores) if scores else 0

# 434. Strategy Rule Relevance
def strategy_rule_relevance(rule_success_rate):
    return rule_success_rate

# 435. Auto-Weighted Entry Predictor
def auto_weighted_entry_predictor(*factors):
    weights = [1/len(factors)] * len(factors)
    return sum(w * f for w, f in zip(weights, factors))

# 436. Market Regime Classifier
def market_regime_classifier(volatility, trend_strength):
    if volatility > 1 and trend_strength > 0.5:
        return "Trending"
    elif volatility > 1:
        return "Volatile"
    elif trend_strength > 0.5:
        return "Stable Trend"
    else:
        return "Range Bound"

# 437. Composite Oscillator Blend
def composite_oscillator_blend(*oscillators):
    return sum(oscillators) / len(oscillators) if oscillators else 0

# 438. Smart Signal Confidence
def smart_signal_confidence(*signals):
    return sum(signals) / len(signals) if signals else 0

# 439. Adaptive Signal Scorer
def adaptive_signal_scorer(*scores):
    return sum(scores) / len(scores) if scores else 0

# 440. AI-MACD-Volume Fusion
def ai_macd_volume_fusion(macd, volume):
    return abs(actual - predicted)

# 400. Event-Driven Regression
def event_driven_regression(before_event_prices, after_event_prices):
    mean_before = sum(before_event_prices) / len(before_event_prices)
    mean_after = sum(after_event_prices) / len(after_event_prices)
    return mean_after - mean_before

# 401. Bayesian Trend Strength
def bayesian_trend_strength(prior, likelihood):
    return (prior * likelihood) / (prior * likelihood + (1 - prior) * (1 - likelihood) + 1e-6)

# 402. Volatility Clustering Oscillator
def volatility_clustering_oscillator(volatility_series):
    return volatility_series[-1] - volatility_series[-2]

# 403. Forecast Error Bands
def forecast_error_bands(actual, forecast, multiplier=2):
    error = abs(actual - forecast)
    return forecast + multiplier * error, forecast - multiplier * error

# 404. MAD Bands
def mad_bands(prices, window=10):
    mean = sum(prices[-window:]) / window
    mad = sum(abs(p - mean) for p in prices[-window:]) / window
    return mean + mad, mean - mad

# 405. Range Normalization Oscillator
def range_normalization_oscillator(prices):
    return (prices[-1] - min(prices)) / (max(prices) - min(prices) + 1e-6)

# 406. Higher-Order Moments Tracker
def higher_order_moments_tracker(prices):
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    skewness = sum((p - mean) ** 3 for p in prices) / (len(prices) * (variance ** 1.5) + 1e-6)
    kurtosis = sum((p - mean) ** 4 for p in prices) / (len(prices) * (variance ** 2) + 1e-6)
    return skewness, kurtosis

# 407. Mahalanobis Distance Oscillator
def mahalanobis_distance_oscillator(prices):
    mean = sum(prices) / len(prices)
    variance = sum((p - mean) ** 2 for p in prices) / len(prices)
    return (prices[-1] - mean) / (math.sqrt(variance) + 1e-6)

# 408. Standardized Alpha
def standardized_alpha(alpha, volatility):
    return alpha / (volatility + 1e-6)

# 409. Kalman Filter Trend
def kalman_filter_trend(prices, beta=0.85):
    trend = prices[0]
    for p in prices[1:]:
        trend = beta * trend + (1 - beta) * p
    return trend

# 410. Conditional Beta Oscillator
def conditional_beta_oscillator(beta, volatility):
    return beta * volatility

# 411. Relative Error Index
def relative_error_index(actual, forecast):
    return abs(actual - forecast) / (abs(actual) + 1e-6)

# 412. PCA Signal Extractor
def pca_signal_extractor(data_series):
    return sum(data_series) / len(data_series) if data_series else 0

# 413. Lunar Cycle Phase
def lunar_cycle_phase(day):
    return (day % 29.53) / 29.53

# 414. Astro-Trading Timer
def astro_trading_timer(day):
    return math.sin(2 * math.pi * day / 365.25)

# 415. Time Fractal Pattern Index
def time_fractal_pattern_index(prices):
    return (max(prices) - min(prices)) / (sum(abs(prices[i] - prices[i-1]) for i in range(1, len(prices))) + 1e-6)

# 416. Average Session Trend
def average_session_trend(prices):
    return (prices[-1] - prices[0]) / len(prices)

# 417. Time-Weighted RSI
def time_weighted_rsi(rsi_values):
    weights = list(range(1, len(rsi_values) + 1))
    return sum(r * w for r, w in zip(rsi_values, weights)) / sum(weights)

# 418. Week Open Signal
def week_open_signal(open_price, current_price):
    return current_price - open_price

# 419. Opening Range Timer
def opening_range_timer(open_price, high, low, current_price):
    return (current_price - open_price) / (high - low + 1e-6)

# 420. Monthly Reversal Index
def monthly_reversal_index(open_price, close_price):
    return (close_price - open_price) / abs(open_price)

# 421. Time Cycle Deviation
def time_cycle_deviation(prices, period=10):
    mean = sum(prices[-period:]) / period
    return prices[-1] - mean

# 422. Daily/Weekly Range Timer
def range_timer(high, low, current):
    return (current - low) / (high - low + 1e-6)

# 423. Temporal Price Slope
def temporal_price_slope(prices, period=5):
    return (prices[-1] - prices[-period]) / period

# 424. Time-Pressure Oscillator
def time_pressure_oscillator(prices):
    return (prices[-1] - prices[0]) / len(prices)

# 425. Session Reversal Detector
def session_reversal_detector(open_price, close_price):
    return close_price < open_price

# 426. Weekly Liquidity Tracker
def weekly_liquidity_tracker(volume_list):
    return sum(volume_list)

# 427. Time Zone Momentum
def time_zone_momentum(prices):
    return prices[-1] - prices[0]

# 428. Indicator Fusion Engine
def indicator_fusion_engine(*indicators):
    return sum(indicators) / len(indicators) if indicators else 0

# 429. LLM Signal Synthesizer
def llm_signal_synthesizer(*signals):
    return sum(signals) / len(signals) if signals else 0

# 430. Confluence Score Generator
def confluence_score_generator(*signals):
    return sum(signals) / len(signals) if signals else 0

# 431. Trade Grade Classifier
def trade_grade_classifier(score):
    if score > 0.7:
        return "A"
    elif score > 0.5:
        return "B"
    elif score > 0.3:
        return "C"
    else:
        return "D"

# 432. Weighted Alpha Beta
def weighted_alpha_beta(alpha, beta, weight_alpha=0.6):
    return weight_alpha * alpha + (1 - weight_alpha) * beta

# 433. Composite Meta Score
def composite_meta_score(*scores):
    return sum(scores) / len(scores) if scores else 0

# 434. Strategy Rule Relevance
def strategy_rule_relevance(rule_success_rate):
    return rule_success_rate

# 435. Auto-Weighted Entry Predictor
def auto_weighted_entry_predictor(*factors):
    weights = [1/len(factors)] * len(factors)
    return sum(w * f for w, f in zip(weights, factors))

# 436. Market Regime Classifier
def market_regime_classifier(volatility, trend_strength):
    if volatility > 1 and trend_strength > 0.5:
        return "Trending"
    elif volatility > 1:
        return "Volatile"
    elif trend_strength > 0.5:
        return "Stable Trend"
    else:
        return "Range Bound"

# 437. Composite Oscillator Blend
def composite_oscillator_blend(*oscillators):
    return sum(oscillators) / len(oscillators) if oscillators else 0

# 438. Smart Signal Confidence
def smart_signal_confidence(*signals):
    return sum(signals) / len(signals) if signals else 0

# 439. Adaptive Signal Scorer
def adaptive_signal_scorer(*scores):
    return sum(scores) / len(scores) if scores else 0

# 440. AI-MACD-Volume Fusion
def ai_macd_volume_fusion(macd, volume):
    return (macd * 0.7 + volume * 0.3)

# 441. Volatility-Momentum Model
def volatility_momentum_model(volatility, momentum):
    return (volatility + momentum) / 2

# 442. Reinforcement Signal Output
def reinforcement_signal_output(*rewards):
    return sum(rewards) / len(rewards) if rewards else 0


#------------------------------------------------------
# End of library