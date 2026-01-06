"""
Valuation Playbook - Flask Backend
Real-time stock valuation using Yahoo Finance
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import yfinance as yf
import numpy as np
import os

app = Flask(__name__, static_folder='static')
CORS(app)

CRORE = 1e7

# Rating thresholds
def rate_revenue(v):
    if v is None: return None
    if v < 1000: return 0
    if v < 5000: return 1
    if v < 20000: return 2
    if v < 50000: return 3
    if v < 100000: return 4
    return 5

def rate_market_cap(v):
    if v is None: return None
    if v < 1000: return 0
    if v < 5000: return 1
    if v < 20000: return 2
    if v < 100000: return 3
    if v < 500000: return 4
    return 5

def rate_peg(v):
    if v is None: return None
    if v < 1.0: return 5
    if v < 1.5: return 4
    if v < 2.0: return 3
    if v < 2.5: return 2
    if v < 3.0: return 1
    return 0

def rate_cagr(v):
    if v is None: return None
    if v < 0: return 0
    if v < 5: return 1
    if v < 10: return 2
    if v < 15: return 3
    if v < 20: return 4
    return 5

def rate_pe_industry(v):
    if v is None: return None
    if v < 0.6: return 5
    if v < 0.8: return 4
    if v < 1.0: return 3
    if v < 1.2: return 2
    if v < 1.5: return 1
    return 0

def rate_rev_mc(v):
    if v is None: return None
    pct = v * 100
    if pct < 5: return 0
    if pct < 10: return 1
    if pct < 15: return 2
    if pct < 25: return 3
    if pct < 40: return 4
    return 5

def rate_ev_ebit(v):
    if v is None: return None
    if v < 7: return 5
    if v < 10: return 4
    if v < 15: return 3
    if v < 20: return 2
    if v < 25: return 1
    return 0

def rate_cmp_fcf(v):
    if v is None: return None
    if v < 10: return 5
    if v < 15: return 4
    if v < 20: return 3
    if v < 30: return 2
    if v < 40: return 1
    return 0

def rate_roic(v):
    if v is None: return None
    if v < 5: return 0
    if v < 10: return 1
    if v < 15: return 2
    if v < 20: return 3
    if v < 30: return 4
    return 5

def rate_roe(v):
    if v is None: return None
    if v < 8: return 0
    if v < 12: return 1
    if v < 15: return 2
    if v < 20: return 3
    if v < 30: return 4
    return 5

def rate_roce(v):
    if v is None: return None
    if v < 10: return 0
    if v < 15: return 1
    if v < 20: return 2
    if v < 25: return 3
    if v < 35: return 4
    return 5

def rate_opm(v):
    if v is None: return None
    if v < 5: return 0
    if v < 10: return 1
    if v < 15: return 2
    if v < 20: return 3
    if v < 30: return 4
    return 5

def rate_volatility(v):
    if v is None: return None
    if v < 10: return 5
    if v < 15: return 4
    if v < 20: return 3
    if v < 25: return 2
    if v < 30: return 1
    return 0

def rate_beta(v):
    if v is None: return None
    if v < 0.6: return 5
    if v < 0.8: return 4
    if v < 1.0: return 3
    if v < 1.2: return 2
    if v < 1.5: return 1
    return 0

def rate_seasonality(v):
    if v is None: return None
    return 2 if v else 5

def rate_rev_volatility(v):
    if v is None: return None
    if v < 10: return 5
    if v < 15: return 3
    if v < 20: return 1
    return 0

def rate_net_debt_profit(v, is_net_cash):
    if is_net_cash: return 5
    if v is None or v < 0: return None
    if v < 1: return 4
    if v < 2: return 3
    if v < 3: return 2
    if v < 5: return 1
    return 0

def rate_quick_ratio(v):
    if v is None: return None
    if v < 0.8: return 0
    if v < 1.0: return 1
    if v < 1.2: return 2
    if v < 1.5: return 3
    if v < 2.0: return 4
    return 5

SEASONAL_SECTORS = ['Consumer Cyclical', 'Consumer Defensive', 'Consumer Discretionary', 'Consumer Staples', 'Retail']

def safe_get(data, *keys, default=None):
    """Safely get nested dictionary values"""
    for key in keys:
        if isinstance(data, dict):
            data = data.get(key, default)
        else:
            return default
    return data if data is not None else default

def analyze_stock(ticker):
    """Analyze a single stock and return all metrics"""
    
    # Normalize ticker
    symbol = ticker.strip().upper()
    if '.' not in symbol:
        symbol = f"{symbol}.NS"
    
    result = {
        'ticker': symbol,
        'name': symbol,
        'sector': None,
        'metrics': {},
        'ratings': {},
        'categoryScores': {},
        'finalScore': None,
        'error': None
    }
    
    try:
        # Fetch stock data
        stock = yf.Ticker(symbol)
        info = stock.info
        
        if not info or info.get('regularMarketPrice') is None:
            result['error'] = f"No data found for {symbol}. Check ticker symbol."
            return result
        
        # Basic info
        result['name'] = info.get('longName') or info.get('shortName') or symbol
        result['sector'] = info.get('sector')
        
        m = result['metrics']
        
        # ============== SCALE ==============
        revenue = info.get('totalRevenue')
        m['revenue'] = revenue / CRORE if revenue else None
        
        market_cap = info.get('marketCap')
        m['marketCap'] = market_cap / CRORE if market_cap else None
        
        # ============== GROWTH ==============
        m['peg'] = info.get('pegRatio')
        
        # CAGR from historical prices (3 years)
        try:
            hist = stock.history(period='3y')
            if len(hist) > 100:
                start_price = hist['Close'].iloc[0]
                end_price = hist['Close'].iloc[-1]
                years = len(hist) / 252  # Trading days per year
                if start_price > 0 and years > 0:
                    m['cagr'] = (pow(end_price / start_price, 1/years) - 1) * 100
        except:
            pass
        
        # ============== VALUE ==============
        m['pe'] = info.get('trailingPE')
        m['forwardPE'] = info.get('forwardPE')
        m['industryPE'] = info.get('forwardPE')  # Using forward PE as proxy
        
        if m['pe'] and m['industryPE'] and m['industryPE'] > 0:
            m['peIndustryRatio'] = m['pe'] / m['industryPE']
        
        if m['revenue'] and m['marketCap'] and m['marketCap'] > 0:
            m['revenueMC'] = m['revenue'] / m['marketCap']
        
        m['eps'] = info.get('trailingEps')
        
        # EV/EBIT
        ev = info.get('enterpriseValue')
        ebit = info.get('ebitda')  # Using EBITDA as proxy for EBIT
        if ev and ebit and ebit > 0:
            m['evEbit'] = ev / ebit
        
        # CMP/FCF
        current_price = info.get('regularMarketPrice')
        fcf = info.get('freeCashflow')
        shares = info.get('sharesOutstanding')
        if current_price and fcf and shares and shares > 0:
            fcf_per_share = fcf / shares
            if fcf_per_share > 0:
                m['cmpFcf'] = current_price / fcf_per_share
        
        # ============== QUALITY ==============
        # ROIC calculation
        operating_income = info.get('operatingIncome') or ebit
        total_debt = info.get('totalDebt', 0) or 0
        total_equity = info.get('totalStockholderEquity', 0) or 0
        cash = info.get('totalCash', 0) or 0
        
        invested_capital = total_debt + total_equity - cash
        if operating_income and invested_capital > 0:
            nopat = operating_income * 0.75  # Assuming 25% tax rate
            m['roic'] = (nopat / invested_capital) * 100
        
        # ROE
        roe = info.get('returnOnEquity')
        m['roe'] = roe * 100 if roe else None
        
        # ROCE
        total_assets = info.get('totalAssets')
        current_liabilities = info.get('totalCurrentLiabilities')
        if operating_income and total_assets and current_liabilities:
            capital_employed = total_assets - current_liabilities
            if capital_employed > 0:
                m['roce'] = (operating_income / capital_employed) * 100
        
        # Operating Margin
        opm = info.get('operatingMargins')
        m['opm'] = opm * 100 if opm else None
        
        # ============== RISK ==============
        # Volatility (annualized from daily returns)
        try:
            hist = stock.history(period='3y')
            if len(hist) > 100:
                returns = hist['Close'].pct_change().dropna()
                if len(returns) > 20:
                    m['volatility'] = returns.std() * np.sqrt(252) * 100
        except:
            pass
        
        # Beta
        m['beta'] = info.get('beta')
        
        # Seasonality
        sector = result['sector']
        m['seasonality'] = any(s in sector for s in SEASONAL_SECTORS) if sector else None
        m['seasonalityText'] = 'Yes' if m['seasonality'] else 'No' if m['seasonality'] is False else 'N/A'
        
        # Revenue Volatility
        try:
            financials = stock.financials
            if financials is not None and 'Total Revenue' in financials.index:
                revenues = financials.loc['Total Revenue'].dropna().head(3)
                if len(revenues) >= 3:
                    mean_rev = revenues.mean()
                    std_rev = revenues.std()
                    if mean_rev > 0:
                        m['revenueVolatility'] = (std_rev / mean_rev) * 100
                        if m['revenueVolatility'] < 10:
                            m['revenueVolatilityText'] = 'Low'
                        elif m['revenueVolatility'] < 15:
                            m['revenueVolatilityText'] = 'Medium'
                        elif m['revenueVolatility'] < 20:
                            m['revenueVolatilityText'] = 'High'
                        else:
                            m['revenueVolatilityText'] = 'Very High'
        except:
            pass
        
        # ============== BALANCE SHEET ==============
        net_debt = total_debt - cash
        m['isNetCash'] = net_debt < 0
        
        net_income = info.get('netIncomeToCommon')
        if m['isNetCash']:
            m['netDebtProfit'] = None
            m['netDebtProfitText'] = 'Net Cash'
        elif net_income and net_income > 0:
            m['netDebtProfit'] = net_debt / net_income
            m['netDebtProfitText'] = f"{m['netDebtProfit']:.2f}"
        else:
            m['netDebtProfit'] = None
            m['netDebtProfitText'] = 'N/A'
        
        m['quickRatio'] = info.get('quickRatio')
        
        # ============== ADDITIONAL ==============
        capex = abs(info.get('capitalExpenditures', 0) or 0)
        m['capex'] = capex / CRORE if capex else None
        if revenue and capex:
            m['capexRevenue'] = (capex / revenue) * 100
        
        # ============== CALCULATE RATINGS ==============
        r = result['ratings']
        r['revenue'] = rate_revenue(m.get('revenue'))
        r['marketCap'] = rate_market_cap(m.get('marketCap'))
        r['peg'] = rate_peg(m.get('peg'))
        r['cagr'] = rate_cagr(m.get('cagr'))
        r['peIndustry'] = rate_pe_industry(m.get('peIndustryRatio'))
        r['revenueMC'] = rate_rev_mc(m.get('revenueMC'))
        r['evEbit'] = rate_ev_ebit(m.get('evEbit'))
        r['cmpFcf'] = rate_cmp_fcf(m.get('cmpFcf'))
        r['roic'] = rate_roic(m.get('roic'))
        r['roe'] = rate_roe(m.get('roe'))
        r['roce'] = rate_roce(m.get('roce'))
        r['opm'] = rate_opm(m.get('opm'))
        r['volatility'] = rate_volatility(m.get('volatility'))
        r['beta'] = rate_beta(m.get('beta'))
        r['seasonality'] = rate_seasonality(m.get('seasonality'))
        r['revenueVolatility'] = rate_rev_volatility(m.get('revenueVolatility'))
        r['netDebtProfit'] = rate_net_debt_profit(m.get('netDebtProfit'), m.get('isNetCash', False))
        r['quickRatio'] = rate_quick_ratio(m.get('quickRatio'))
        
        # ============== CALCULATE CATEGORY SCORES ==============
        def safe_avg(values):
            valid = [v for v in values if v is not None]
            return sum(valid) / len(valid) if valid else None
        
        cs = result['categoryScores']
        cs['scale'] = safe_avg([r['revenue'], r['marketCap']])
        cs['growth'] = safe_avg([r['peg'], r['cagr']])
        cs['value'] = safe_avg([r['peIndustry'], r['revenueMC'], r['evEbit'], r['cmpFcf']])
        cs['quality'] = safe_avg([r['roic'], r['roe'], r['roce'], r['opm']])
        cs['risk'] = safe_avg([r['volatility'], r['beta'], r['seasonality'], r['revenueVolatility']])
        cs['balance'] = safe_avg([r['netDebtProfit'], r['quickRatio']])
        
        # ============== CALCULATE FINAL SCORE ==============
        weights = {
            'scale': 0.15,
            'growth': 0.15,
            'value': 0.25,
            'quality': 0.25,
            'risk': 0.10,
            'balance': 0.10
        }
        
        weighted_sum = 0
        total_weight = 0
        for cat, weight in weights.items():
            if cs.get(cat) is not None:
                weighted_sum += weight * cs[cat]
                total_weight += weight
        
        result['finalScore'] = weighted_sum / total_weight if total_weight > 0 else None
        
        return result
        
    except Exception as e:
        result['error'] = f"Error analyzing {symbol}: {str(e)}"
        return result


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """Analyze one or more stocks"""
    data = request.json
    tickers = data.get('tickers', [])
    
    if not tickers:
        return jsonify({'error': 'No tickers provided'}), 400
    
    results = []
    for ticker in tickers:
        result = analyze_stock(ticker)
        results.append(result)
    
    # Sort by score (descending)
    results.sort(key=lambda x: x.get('finalScore') or 0, reverse=True)
    
    return jsonify({'results': results})


@app.route('/api/analyze/<ticker>')
def api_analyze_single(ticker):
    """Analyze a single stock"""
    result = analyze_stock(ticker)
    return jsonify(result)


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
