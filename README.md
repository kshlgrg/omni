# Omni Technical Indicator Library

A comprehensive Python library containing over 400 technical indicators, statistical functions, and trading utilities. Designed for algorithmic trading, quantitative analysis, and financial research.

## Features

- **400+ Indicators**: From standard Moving Averages (SMA, EMA) to advanced oscillators (RSI, MACD, Stochastic) and exotic indicators (Ehlers, Hurst, Fractal).
- **Zero Dependencies**: Pure Python implementation (standard library + `math`). *Note: Some functions may require `numpy` or `pandas` if uncommented or extended.*
- **Easy Integration**: Simple function calls with flexible parameters.
- **Optimized**: Efficient implementations for critical indicators like DEMA, TEMA, and VIDYA.

## Installation

Simply copy the `core.py` file into your project directory.

```bash
# Clone the repository
git clone https://github.com/yourusername/omni.git
cd omni
```

## Usage

Import the library and use the functions directly.

```python
import core as omni

prices = [100, 101, 102, 101, 103, 105, 104, 106]

# Calculate SMA
sma_val = omni.sma(prices, period=3)
print(f"SMA: {sma_val}")

# Calculate RSI
rsi_val = omni.rsi(prices, period=14)
print(f"RSI: {rsi_val}")

# Calculate TEMA
tema_val = omni.tema(prices, period=5)
print(f"TEMA: {tema_val}")
```

## List of Indicators

### Moving Averages
- SMA (Simple Moving Average)
- EMA (Exponential Moving Average)
- WMA (Weighted Moving Average)
- DEMA (Double Exponential Moving Average)
- TEMA (Triple Exponential Moving Average)
- VWMA (Volume Weighted Moving Average)
- HMA (Hull Moving Average)
- ZLEMA (Zero Lag EMA)
- KAMA (Kaufman Adaptive Moving Average)
- ALMA (Arnaud Legoux Moving Average)
- T3 (Tillson T3 Moving Average)
- VIDYA (Variable Index Dynamic Average)
- LSMA (Least Squares Moving Average)
- Exponential Hull MA
- HMA-ZL (Zero Lag Hull MA)
- Gaussian Filtered MA
- Sine-Weighted MA
- Triangular Moving Average
- Recursive MA
- Median Moving Average

### Oscillators
- RSI (Relative Strength Index)
- Stochastic Oscillator
- MACD (Moving Average Convergence Divergence)
- ROC (Rate of Change)
- CCI (Commodity Channel Index)
- TRIX (Triple Exponential Average)
- Ultimate Oscillator
- Williams %R
- ADX (Average Directional Index)
- Momentum
- CMO (Chande Momentum Oscillator)
- RVI (Relative Vigor Index)
- Connors RSI
- KST (Know Sure Thing)
- SMI (Stochastic Momentum Index)
- TSI (True Strength Index)
- PPO (Percentage Price Oscillator)
- QQE MOD
- TTM Wave
- Z-Score Momentum
- Adaptive Stochastic
- Composite Momentum Oscillator
- Smoothed Ultimate Oscillator
- TRIX + Momentum Hybrid
- RSI Divergence Strength
- MACD Z-Score
- RSI Slope
- Smoothed Chande
- Dynamic KST
- Price ROC Momentum
- Aroon Momentum
- Fibonacci RSI
- Fractal Momentum
- Median Momentum
- TSI of ROC
- ADX Oscillator
- RSI Ribbon
- Fisher of PPO
- Composite Oscillator Wave
- TSI-MACD Blend
- Momentum-VIX Oscillator
- RSI-MACD Fusion
- BOP Oscillator
- True Momentum Bands
- Adaptive RSI-PPO
- Inverse TSI
- Normalized ROC Oscillator
- Oscillator Divergence Heatmap
- Laguerre Composite Oscillator
- Multi-Momentum Oscillator
- RSI Histogram
- PPO Crossover Strength
- RSI-KDJ Hybrid
- Adaptive CCI
- Volume-Momentum Oscillator
- Fractal PPO
- RSI Smoothing Oscillator
- DMI Oscillator
- TRIX Histogram
- Trend-Slope Oscillator

### Volatility
- ATR (Average True Range)
- Bollinger Bands
- Keltner Channels
- Donchian Channels
- Standard Deviation
- Variance
- CV (Coefficient of Variation)
- HV (Historical Volatility)
- Mass Index
- Chaikin Volatility
- Ulcer Index
- VIX Fix
- Dynamic ATR
- ATR Bands
- ATR Stop Loss
- MAD Volatility
- Volatility Score
- Efficiency Volatility
- Normalized Volatility Ratio
- Standard Deviation Oscillator
- Volatility Oscillator
- Price Noise Ratio
- Variance Slope
- ATR Trend Filter
- Rolling Kurtosis
- GARCH(1,1) Volatility
- Quantile Volatility Bands
- Historical Variance Channel
- Composite Volatility Index
- ATR of Bollinger Width
- Squeeze Momentum
- Composite Noise Filter
- Rolling IQR
- Tail Risk Index
- Entropy Volatility
- Skew-Adjusted ATR
- TTM Volatility Cloud
- HMA Volatility
- Bollinger Band Break Strength
- Keltner Expansion Ratio
- Choppiness Oscillator
- Volatility Clustering Oscillator

### Volume
- OBV (On-Balance Volume)
- A/D (Accumulation/Distribution)
- MFI (Money Flow Index)
- CMF (Chaikin Money Flow)
- VWAP (Volume Weighted Average Price)
- EOM (Ease of Movement)
- NVI (Negative Volume Index)
- PVI (Positive Volume Index)
- VROC (Volume Rate of Change)
- PVT (Price Volume Trend)
- Klinger Oscillator
- Dynamic VWAP
- Anchored VWAP
- VWAP Bands
- Cumulative Volume Delta
- VWMA Envelope
- Volume at Price
- Time-Weighted Volume
- Range-Weighted Volume
- Money Flow Diffusion
- Volume RSI
- Volume Profile Dynamic Zones
- Peak Volume Price
- Volume Trend Deviation
- Volume Pressure Index
- Volume Flow Index
- Volume Order Book Pressure
- Delta Volume Zones
- Bid-Ask Imbalance
- Volume Surge Strength
- Volume Speed Oscillator
- Adaptive Volume Pressure
- VWAP ROC
- Fractal Volume
- OBV ROC

### Cycle & Signal Processing
- Ehlers MESA Indicator
- Ehlers Cycle Scanner
- Roofing Filter V2
- Ehlers Detrender
- Ehlers Dominant Wave
- Adaptive Band-Pass Filter
- Gaussian Hilbert Filter
- Adaptive Cycle Phase
- Trend vs Cycle Ratio
- Seasonal FFT Strength
- Composite Bandpass Tracker
- Homodyne Peak Tracker
- Digital Sine Filter
- Centered BandPass Oscillator
- Decycler Oscillator
- Ehler’s Inverse Roofing
- Cycles Envelope Tracker
- Composite Dominant Phase
- Ehlers Phase Accumulator
- Bandpass Filter Trend Strength
- Hurst Exponent Oscillator
- ADF Test
- Autocorrelation Window
- Dynamic Z-score Bands
- Rolling Regression Fit
- Kurtosis Oscillator
- Gaussian Anomaly Detection
- Entropy of Close
- Probability Envelope
- Time Series Prediction Deviation
- Event-Driven Regression
- Bayesian Trend Strength
- Forecast Error Bands
- MAD Bands
- Range Normalization Oscillator
- Higher-Order Moments Tracker
- Mahalanobis Distance Oscillator
- Standardized Alpha
- Kalman Filter Trend
- Conditional Beta Oscillator
- Relative Error Index
- PCA Signal Extractor
- Lunar Cycle Phase
- Astro-Trading Timer
- Time Fractal Pattern Index
- Average Session Trend
- Time-Weighted RSI
- Week Open Signal
- Opening Range Timer
- Monthly Reversal Index
- Time Cycle Deviation
- Daily/Weekly Range Timer
- Temporal Price Slope
- Time-Pressure Oscillator
- Session Reversal Detector
- Weekly Liquidity Tracker
- Time Zone Momentum

### Machine Learning & Composite
- Indicator Fusion Engine
- LLM Signal Synthesizer
- Confluence Score Generator
- Trade Grade Classifier
- Weighted Alpha Beta
- Composite Meta Score
- Strategy Rule Relevance
- Auto-Weighted Entry Predictor
- Market Regime Classifier
- Composite Oscillator Blend
- Smart Signal Confidence
- Adaptive Signal Scorer
- AI-MACD-Volume Fusion
- Volatility-Momentum Model
- Reinforcement Signal Output

## Contributing

Contributions are welcome! Please submit a Pull Request with your new indicators or improvements.

## License

MIT License
