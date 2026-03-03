"""Patch Semantic_Search_Strategy.ipynb: cache descriptions and keep report cell schema-safe."""
import json
from pathlib import Path

nb_path = Path("Semantic_Search_Strategy.ipynb")
nb = json.loads(nb_path.read_text(encoding="utf-8"))


def src(text: str):
    lines = text.split("\n")
    return [line + "\n" for line in lines[:-1]] + ([lines[-1]] if lines[-1] else [])


# Cell 7: compact universes
nb["cells"][7]["source"] = src(
"""# S2A - Equity and ETF universes
_SP50 = ['AAPL','MSFT','NVDA','AMZN','META','GOOGL','BRK-B','LLY','AVGO','JPM','TSLA','UNH','V','XOM','MA','JNJ','PG','HD','COST','MRK','ABBV','CVX','KO','BAC','PEP','ADBE','TMO','AMD','NFLX','CRM','WMT','ORCL','MCD','QCOM','TXN','PM','ABT','NEE','DIS','CSCO','INTC','WFC','RTX','INTU','AMGN','MS','UPS','HON','LOW','CAT']
_ETFS = ['SPY','QQQ','IWM','TLT','IEF','GLD','SLV','VNQ','EFA','EEM','XLK','XLF','XLV','XLE','XLI','XLY','XLP','XLU','BND','LQD','HYG','TIP','DBC','USO','ARKK','SOXX','ICLN','MTUM','VLUE','USMV','VIG','DVY','QUAL','VTI','DIA','IJH','IJR','VEA','VWO','HACK']"""
)

# Cell 12: cached descriptions + explicit exception type
nb["cells"][12]["source"] = src(
"""# S3B - Description fetch and expansion logic
_DESC_CACHE = {}

def _descs(tickers, workers=8):
    missing = [t for t in tickers if t not in _DESC_CACHE]
    if missing:
        def _one(t):
            try:
                return t, yf.Ticker(t).info.get('longBusinessSummary', '') or ''
            except Exception:
                return t, ''
        with ThreadPoolExecutor(workers) as pool:
            _DESC_CACHE.update(pool.map(_one, missing))
    return {t: _DESC_CACHE[t] for t in tickers if _DESC_CACHE.get(t)}

def expand(seeds, universe, k=3):
    meta = _descs(list(dict.fromkeys(seeds + universe)))
    ul = [t for t in universe if meta.get(t)]
    sl = [t for t in seeds if meta.get(t)]
    if not ul or not sl:
        print('[S3 warn] insufficient descriptions')
        return {'seed_with_desc': 0, 'universe_with_desc': 0, 'top_k': k, 'expanded_count': len(seeds), 'expanded': seeds}
    sim = _norm(_embed([meta[t] for t in sl])) @ _norm(_embed([meta[t] for t in ul])).T
    expanded = list(dict.fromkeys(seeds + sum([[ul[j] for j in sim[i].argsort()[::-1] if ul[j] != s][:k] for i, s in enumerate(sl)], [])))
    return {'seed_with_desc': len(sl), 'universe_with_desc': len(ul), 'top_k': k, 'expanded_count': len(expanded), 'expanded': expanded}"""
)

# Cell 21: schema-safe report writer
nb["cells"][21]["source"] = src(
r"""# S6A - Report writer
from datetime import datetime

def make_report(rt, sig, exp, hdg, opt, path='run_report.md'):
    w_rows = '\n'.join(f'| {t} | {v:.1%} |' for t, v in opt['weights'].items())
    s1_outputs = [f"env_loaded={rt.get('env_loaded')}", f"deps_ok={rt.get('deps_ok')}"]
    if 'code_loc_total' in rt: s1_outputs.append(f"code_loc_total={rt.get('code_loc_total')}")
    if 'loc_budget_ok' in rt: s1_outputs.append(f"loc_budget_ok={rt.get('loc_budget_ok')}")
    secs = [
        f"## S1 Runtime and Environment\n**What was done:** Loaded .env keys and validated runtime prerequisites.\n**Inputs:** .env at project root/parent.\n**Outputs:** {', '.join(s1_outputs)}\n**Derivation:** `env_loaded = bool(GEMINI_API_KEY and QUIVER_API_KEY)`",
        f"## S2 Congressional Signal\n**What was done:** Fetched Quiver trades, normalised schema, computed net-buy seeds over 30 days.\n**Inputs:** Quiver API /beta/live/congresstrading, last 30 days, SP50 universe filter.\n**Outputs:** raw_rows={sig['raw_rows']}, recent_rows={sig['recent_rows']}, buy_count={sig['buy_count']}, sell_count={sig['sell_count']}, seed_count={sig['seed_count']}\n**Seeds:** {sig['seeds']}\n**Derivation:** `seeds = sort((buys - sells) & universe)`",
        f"## S3 Semantic Expansion\n**What was done:** Embedded business descriptions via Gemini, computed cosine similarity, selected top-k non-self matches per seed.\n**Inputs:** {exp['seed_with_desc']} seed descs, {exp['universe_with_desc']} universe descs. Model: gemini-embedding-001.\n**Outputs:** top_k={exp['top_k']}, expanded_count={exp['expanded_count']}\n**Expanded:** {exp['expanded']}\n**Derivation:** `sim = norm(S_emb) @ norm(U_emb).T`; top-k per row excluding self-match.",
        f"## S4 Semantic Hedges\n**What was done:** Ranked ETFs by lowest avg semantic similarity; validated by realised covariance vs internal baseline.\n**Outputs:** semantic_candidates={hdg['semantic_candidates']}, validated_hedges={hdg['validated_hedges']}, internal_cov_baseline={hdg['internal_cov_baseline']}, hedge_count={hdg['hedge_count']}\n**Hedges:** {hdg['hedges']}\n**Derivation:** `avg_sim[e]=mean(sim(P,e))`; keep where `mean(cov(e,P)) < baseline`.",
        f"## S5 Optimization\n**What was done:** Max-Sharpe optimisation over expanded equities + validated hedges.\n**Inputs:** {len(opt['weights'])} tickers, 2-year daily prices, rf={opt['rf_assumption']}.\n**Outputs:** ann_return={opt['ann_return']:.1%}, ann_vol={opt['ann_vol']:.1%}, sharpe={opt['sharpe']}, rf_assumption={opt['rf_assumption']}\n**Derivation:** `w* = argmax (w*mu-rf)/sqrt(w*Sigma*w)` s.t. sum(w)=1, w>=0.",
        f"## Final Portfolio Summary\n| Ticker | Weight |\n|--------|--------|\n{w_rows}",
    ]
    Path(path).write_text(f"# Run Report - {datetime.now():%Y-%m-%d %H:%M}\n\n" + "\n\n".join(secs), encoding='utf-8')
    print(f'S6 PASS -> {path}')"""
)

nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("Notebook patch complete.")
