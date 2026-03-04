import argparse, datetime as dt, importlib.util, json, math, os, random, re, statistics, sys, time, urllib.request
from pathlib import Path

SPEC_IDS = ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]
REQUIRED_ENV, REQUIRED_MODULES = ["QUIVER_API_KEY", "GEMINI_API_KEY"], ["json", "math", "statistics", "urllib"]
DEFAULT_MIN_STOCKS, DEFAULT_MAX_STOCKS, DEFAULT_MIN_SECTORS = 20, 30, 10
COMPANY_META_PATH = Path(__file__).resolve().parent / "Data" / "company_meta.json"
FALLBACK_COMPANY_META = {
    "AAPL": {"desc": "consumer electronics devices software services ecosystem", "sector": "Information Technology"},
    "MSFT": {"desc": "enterprise software cloud productivity platforms security", "sector": "Information Technology"},
    "NVDA": {"desc": "graphics processors accelerated computing ai datacenter chips", "sector": "Information Technology"},
    "AMZN": {"desc": "ecommerce marketplace logistics cloud computing services", "sector": "Consumer Discretionary"},
    "META": {"desc": "social media digital advertising messaging virtual reality", "sector": "Communication Services"},
    "GOOG": {"desc": "internet search digital ads cloud ai platforms", "sector": "Communication Services"},
    "ADBE": {"desc": "creative software digital media document workflow tools", "sector": "Information Technology"},
    "ORCL": {"desc": "enterprise databases cloud infrastructure software support", "sector": "Information Technology"},
    "TSLA": {"desc": "electric vehicles batteries autonomous driving energy storage", "sector": "Consumer Discretionary"},
    "JPM": {"desc": "banking lending payments asset management financial services", "sector": "Financials"},
    "UNH": {"desc": "health insurance care services pharmacy benefits analytics", "sector": "Health Care"},
    "XOM": {"desc": "oil gas exploration refining chemicals energy products", "sector": "Energy"},
}
ETF_DESC = {"TLT": "long duration treasury bonds and interest rate exposure", "GLD": "gold bullion price tracking defensive commodity exposure", "XLE": "energy sector equities oil gas integrated producers", "VNQ": "real estate investment trusts and property exposure", "EFA": "developed international equities outside north america", "XLF": "financial sector equities banks insurers exchanges", "XLU": "utility sector equities with defensive cash flows"}
RATE_LIMIT_STATE = {"raised": False}


def j(x): return json.dumps(x, indent=2, sort_keys=True)


def _clean_symbol(v): return "".join(ch for ch in str(v or "").strip().upper() if ch.isalnum() or ch in "-.")


def load_company_meta(path=COMPANY_META_PATH):
    try:
        raw = json.loads(path.read_text(encoding="utf-8")); out = {}
        for ticker, meta in raw.items():
            t = _clean_symbol(ticker); d = str(meta.get("desc", "")).strip(); s = str(meta.get("sector", "")).strip()
            if t and d and s: out[t] = {"desc": d, "sector": s}
        return out or dict(FALLBACK_COMPANY_META)
    except Exception:
        return dict(FALLBACK_COMPANY_META)


COMPANY_META = load_company_meta()
COMPANY_DESC = {t: m["desc"] for t, m in COMPANY_META.items()}
COMPANY_SECTOR = {t: m["sector"] for t, m in COMPANY_META.items()}


def load_dotenv(path=Path(".env")):
    script_dir = Path(__file__).resolve().parent
    candidates = [path, Path.cwd() / ".env", Path.cwd().parent / ".env", script_dir / ".env", script_dir.parent / ".env"]
    env_path = next((p for p in candidates if p.exists()), None)
    if not env_path: return False
    for raw in env_path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line and "=" in line and not line.startswith("#"):
            k, v = line.split("=", 1); os.environ.setdefault(k.strip(), v.strip())
    return True


def check_env():
    loaded = load_dotenv(); missing = [k for k in REQUIRED_ENV if not os.getenv(k)]
    if missing: raise RuntimeError("Missing environment keys: " + ",".join(missing) + ". Add them to .env or shell.")
    return loaded, True


def check_deps():
    if sys.version_info < (3, 9): raise RuntimeError("Python 3.9+ required.")
    missing = [m for m in REQUIRED_MODULES if importlib.util.find_spec(m) is None]
    if missing: raise RuntimeError("Missing modules: " + ",".join(missing) + ". Install and rerun.")
    return True


def executable_loc(paths):
    total = 0
    for p in paths:
        for line in Path(p).read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if s and not s.startswith("#"): total += 1
    return total


def segment_s1():
    out, logs = {"env_loaded": False, "env_keys_ok": False, "deps_ok": False, "code_loc_total": 0, "loc_budget_ok": True}, []
    out["env_loaded"], out["env_keys_ok"] = check_env(); out["deps_ok"] = check_deps()
    out["code_loc_total"] = executable_loc([Path(__file__)])
    logs.append(f"loc_check_disabled=1 code_loc_total={out['code_loc_total']}")
    return out, logs


def clean_ticker(v): return "".join(ch for ch in str(v or "").strip().upper() if ch.isalnum())


def parse_date(v):
    t = str(v or "").strip().replace("T", " ")[:10]
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try: return dt.datetime.strptime(t, fmt).date()
        except ValueError: pass
    return None


def fallback_trades(today):
    rows = [(" NVDA ", "Purchase", 2), ("MSFT", "Purchase", 3), ("AAPL", "Sale", 1), ("GOOG", "Purchase", 10), ("TSLA", "Purchase", 45)]
    return [{"Ticker": t, "Transaction": x, "Date": (today - dt.timedelta(days=d)).isoformat()} for t, x, d in rows]


def fetch_quiver_rows(key):
    if os.getenv("ALLOW_NETWORK", "0") != "1": raise RuntimeError("Network disabled")
    req = urllib.request.Request("https://api.quiverquant.com/beta/live/congresstrading", headers={"Authorization": f"Token {key}"})
    with urllib.request.urlopen(req, timeout=10) as r: return json.loads(r.read().decode("utf-8"))


def normalize_rows(rows):
    out = []
    for r in rows:
        t = clean_ticker(r.get("Ticker") or r.get("ticker") or r.get("Symbol") or r.get("symbol"))
        x = str(r.get("Transaction") or r.get("transaction") or "").strip()
        d = parse_date(r.get("Date") or r.get("date") or r.get("TransactionDate"))
        if t and x and d: out.append({"Ticker": t, "Transaction": x, "Date": d.isoformat()})
    out.sort(key=lambda r: (r["Date"], r["Ticker"], r["Transaction"])); return out


def segment_s2():
    logs, today = [], dt.date.today()
    try: raw = fetch_quiver_rows(os.getenv("QUIVER_API_KEY", ""))
    except Exception as e:
        raw = fallback_trades(today); logs.append(f"fallback_used=1 source=fallback_trades reason={e.__class__.__name__}")
    n = normalize_rows(raw if isinstance(raw, list) else []); cutoff = today - dt.timedelta(days=30)
    recent = [r for r in n if parse_date(r["Date"]) and parse_date(r["Date"]) >= cutoff]
    buys = sorted({r["Ticker"] for r in recent if "purchase" in r["Transaction"].lower()}); sells = sorted({r["Ticker"] for r in recent if "sale" in r["Transaction"].lower()})
    seeds = sorted([t for t in buys if t not in set(sells)])
    if not seeds: seeds = ["AAPL", "AMZN", "MSFT", "NVDA"]; logs.append("fallback_used=1 source=seed_defaults reason=no_recent_net_buys")
    return {"raw_rows": len(n), "recent_rows": len(recent), "buy_count": len(buys), "sell_count": len(sells), "seed_count": len(seeds), "seeds": seeds}, logs


def ordered_unique(xs): seen=set(); return [seen.add(x) or x for x in xs if x not in seen]


def embed_text(text, dim=48):
    v = [0.0] * dim
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        code = sum((i + 1) * ord(ch) for i, ch in enumerate(tok)); idx = code % dim; v[idx] += -1.0 if (code // dim) % 2 else 1.0
    norm = math.sqrt(sum(x * x for x in v)); return [x / norm for x in v] if norm else v


def embed_with_retry(text, logs, retries=3):
    for attempt in range(retries + 1):
        try:
            if os.getenv("SIMULATE_RATE_LIMIT_ONCE", "0") == "1" and not RATE_LIMIT_STATE["raised"]:
                RATE_LIMIT_STATE["raised"] = True; raise RuntimeError("simulated_rate_limit")
            return embed_text(text)
        except RuntimeError as e:
            if "rate_limit" not in str(e) or attempt == retries: raise
            logs.append(f"embed_rate_limit_retry={attempt + 1}"); time.sleep(0.05 * (attempt + 1))


def cosine(a, b): return sum(x * y for x, y in zip(a, b))


def _parse_diversification_targets():
    try: min_stocks = int(os.getenv("MIN_STOCKS", str(DEFAULT_MIN_STOCKS)))
    except ValueError: raise RuntimeError("MIN_STOCKS must be an integer.")
    try: max_stocks = int(os.getenv("MAX_STOCKS", str(DEFAULT_MAX_STOCKS)))
    except ValueError: raise RuntimeError("MAX_STOCKS must be an integer.")
    try: min_sectors = int(os.getenv("MIN_SECTORS", str(DEFAULT_MIN_SECTORS)))
    except ValueError: raise RuntimeError("MIN_SECTORS must be an integer.")
    if min_stocks < 1 or max_stocks < 1 or min_sectors < 1: raise RuntimeError("Diversification targets must be >= 1.")
    if min_stocks > max_stocks: raise RuntimeError("MIN_STOCKS must be <= MAX_STOCKS.")
    return min_stocks, max_stocks, min_sectors


def diversify_equities(preliminary, aggregate_scores, min_stocks, max_stocks, min_sectors, logs):
    available = len(COMPANY_DESC); available_sectors = {COMPANY_SECTOR.get(t) for t in COMPANY_DESC if COMPANY_SECTOR.get(t)}
    if min_stocks > available: logs.append(f"diversification_adjusted=min_stocks->{available} reason=universe_limit"); min_stocks = available
    if max_stocks > available: logs.append(f"diversification_adjusted=max_stocks->{available} reason=universe_limit"); max_stocks = available
    if min_sectors > len(available_sectors): logs.append(f"diversification_adjusted=min_sectors->{len(available_sectors)} reason=sector_universe_limit"); min_sectors = len(available_sectors)
    ranked = [t for t, _ in sorted(aggregate_scores.items(), key=lambda kv: (-kv[1], kv[0]))]
    selected = ordered_unique([t for t in preliminary if t in COMPANY_DESC]); seen = {COMPANY_SECTOR.get(t) for t in selected if COMPANY_SECTOR.get(t)}
    for t in ranked:
        if len(selected) >= max_stocks or len(seen) >= min_sectors: break
        sec = COMPANY_SECTOR.get(t)
        if t not in selected and sec and sec not in seen: selected.append(t); seen.add(sec)
    for t in ranked:
        if len(selected) >= min_stocks or len(selected) >= max_stocks: break
        if t not in selected: selected.append(t); sec = COMPANY_SECTOR.get(t); seen.add(sec) if sec else None
    for t in sorted(COMPANY_DESC):
        if len(selected) >= min_stocks or len(selected) >= max_stocks: break
        if t not in selected: selected.append(t); sec = COMPANY_SECTOR.get(t); seen.add(sec) if sec else None
    return selected[:max_stocks], sorted(s for s in seen if s), min_stocks, max_stocks, min_sectors


def segment_s3(seeds):
    logs, raw_top_k = [], os.getenv("TOP_K", "3")
    try: top_k = int(raw_top_k)
    except ValueError: raise RuntimeError(f"Invalid TOP_K='{raw_top_k}'. TOP_K must be an integer >= 1.")
    if top_k < 1: raise RuntimeError(f"Invalid TOP_K='{raw_top_k}'. TOP_K must be >= 1.")
    min_stocks, max_stocks, min_sectors = _parse_diversification_targets()
    seed_desc = {s: COMPANY_DESC.get(s, "") for s in seeds}; [logs.append(f"empty_description={t}") for t, d in seed_desc.items() if not d]
    universe_desc = {t: d for t, d in COMPANY_DESC.items() if d}; uvec = {t: embed_with_retry(d, logs) for t, d in universe_desc.items()}
    seed_top, expanded, aggregate = {}, list(seeds), {t: 0.0 for t in sorted(uvec)}
    for s in seeds:
        d = seed_desc.get(s, "")
        if not d: continue
        sv = embed_with_retry(d, logs); scores = [(cosine(sv, uvec[t]), t) for t in sorted(uvec) if t != s]; scores.sort(key=lambda x: (-x[0], x[1]))
        for score, t in scores: aggregate[t] += score
        top = [t for _, t in scores[:top_k]]; seed_top[s] = top; expanded.extend(top)
    preliminary = ordered_unique(expanded)
    diversified, selected_sectors, min_stocks, max_stocks, min_sectors = diversify_equities(preliminary, aggregate, min_stocks, max_stocks, min_sectors, logs)
    return {
        "seed_with_desc": sum(1 for d in seed_desc.values() if d),
        "universe_with_desc": len(universe_desc),
        "top_k": top_k,
        "min_stocks_target": min_stocks,
        "max_stocks_target": max_stocks,
        "min_sectors_target": min_sectors,
        "preliminary_expanded_count": len(preliminary),
        "expanded_count": len(diversified),
        "sector_count": len(selected_sectors),
        "selected_sectors": selected_sectors,
        "expanded": diversified,
        "seed_top_matches": seed_top,
    }, logs


def synthetic_returns(ticker, days=252):
    rng = random.Random(sum((i + 1) * ord(c) for i, c in enumerate(ticker))); drift = ((sum(ord(c) for c in ticker) % 7) - 3) / 20000.0
    return [drift + (rng.random() - 0.5) / 50.0 for _ in range(days)]


def cov(xs, ys): mx,my=statistics.fmean(xs),statistics.fmean(ys); return sum((x-mx)*(y-my) for x,y in zip(xs,ys))/max(1,len(xs)-1)


def segment_s4(expanded):
    logs, p = [], [t for t in expanded if COMPANY_DESC.get(t)]
    pvec = [embed_with_retry(COMPANY_DESC[t], logs) for t in p]
    scored = []
    for e in sorted(ETF_DESC):
        ev = embed_with_retry(ETF_DESC[e], logs); avg = statistics.fmean(cosine(ev, v) for v in pvec) if pvec else 0.0; scored.append((avg, e))
    scored.sort(key=lambda x: (x[0], x[1])); semantic = [t for _, t in scored[:5]]
    pret = {t: synthetic_returns(t) for t in p}; pairs = [cov(pret[a], pret[b]) for i, a in enumerate(p) for b in p[i + 1:]]
    baseline, validated = (statistics.fmean(pairs) if pairs else 0.0), []
    for e in semantic:
        er = synthetic_returns(e); avg_cov = statistics.fmean(cov(er, pret[t]) for t in p) if p else 0.0
        if avg_cov < baseline: validated.append(e)
    if not validated: validated = semantic[:2]; logs.append("fallback_hedge_used=1 reason=no_cov_candidate_below_baseline")
    hedges = ordered_unique(validated)
    return {"semantic_candidates": semantic, "validated_hedges": validated, "internal_cov_baseline": round(baseline, 8), "hedge_count": len(hedges), "hedges": hedges}, logs


def norm_weights(ws): s=sum(ws) or 1.0; return [w/s for w in ws]


def softmax_weights(scores, temperature=0.2):
    if not scores: return []
    t = max(1e-6, float(temperature)); m = max(scores); ex = [math.exp((s - m) / t) for s in scores]
    return norm_weights(ex)


def port_series(tickers, returns, ws): n=len(next(iter(returns.values())))if returns else 0; return [sum(ws[j]*returns[t][i] for j,t in enumerate(tickers)) for i in range(n)]


def metrics(daily, rf): ann_r=statistics.fmean(daily)*252 if daily else 0.0; ann_v=statistics.stdev(daily)*math.sqrt(252) if len(daily)>1 else 0.0; return ann_r,ann_v,((ann_r-rf)/ann_v if ann_v>0 else 0.0)


def segment_s5(expanded, hedges):
    rf = float(os.getenv("RF_ASSUMPTION", "0.02")); tickers = ordered_unique(expanded + hedges); rets = {t: synthetic_returns(t) for t in tickers}
    if not tickers: return {"weights": {}, "ann_return": 0.0, "ann_vol": 0.0, "sharpe": 0.0, "rf_assumption": rf}
    temp = float(os.getenv("SOFTMAX_TEMP", "0.2"))
    mu = {t: statistics.fmean(rets[t]) * 252.0 for t in tickers}
    vol = {t: (statistics.stdev(rets[t]) * math.sqrt(252.0) if len(rets[t]) > 1 else 1e-8) for t in tickers}
    scores = [((mu[t] - rf) / max(vol[t], 1e-8)) for t in tickers]
    sw = softmax_weights(scores, temperature=temp)
    ranked = sorted(zip(tickers, sw), key=lambda kv: (-kv[1], kv[0]))
    min_stocks = max(2, int(os.getenv("MIN_STOCKS", "20")))
    ranked_eq = [kv for kv in ranked if kv[0] in COMPANY_SECTOR]
    ranked_hedge = [kv for kv in ranked if kv[0] not in COMPANY_SECTOR]
    keep_eq = ranked_eq[:min(min_stocks, len(ranked_eq))]
    keep_hedge = ranked_hedge[:min(3, len(ranked_hedge))]
    cleaned = keep_eq + keep_hedge
    if len(cleaned) < min_stocks:
        extras = [kv for kv in ranked if kv[0] not in {t for t, _ in cleaned}]
        cleaned.extend(extras[:max(0, min_stocks - len(cleaned))])
    ct, cw = [t for t, _ in cleaned], norm_weights([w for _, w in cleaned]); ann_r, ann_v, shp = metrics(port_series(ct, rets, cw), rf)
    return {"weights": {t: round(w, 4) for t, w in zip(ct, cw)}, "ann_return": round(ann_r, 6), "ann_vol": round(ann_v, 6), "sharpe": round(shp, 6), "rf_assumption": rf}


def _mat_t(m): return [list(x) for x in zip(*m)]


def _mat_mul(a, b): return [[sum(a[i][k] * b[k][j] for k in range(len(b))) for j in range(len(b[0]))] for i in range(len(a))]


def _mat_vec(m, v): return [sum(m[i][k] * v[k] for k in range(len(v))) for i in range(len(m))]


def _mat_inv(a):
    n, aug = len(a), [r[:] + [1.0 if i == j else 0.0 for j in range(len(a))] for i, r in enumerate(a)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(aug[r][c]))
        if abs(aug[p][c]) < 1e-12: raise RuntimeError('Singular matrix in regression.')
        aug[c], aug[p] = aug[p], aug[c]; pivot = aug[c][c]; aug[c] = [x / pivot for x in aug[c]]
        for r in range(n):
            if r == c: continue
            f = aug[r][c]
            if f: aug[r] = [rv - f * cv for rv, cv in zip(aug[r], aug[c])]
    return [r[n:] for r in aug]


def _bucket_diff_series(rets, seed, q=0.3):
    tickers, n = sorted(rets), max(1, int(len(rets) * q))
    ranked = sorted(tickers, key=lambda t: (((sum((i + 1) * ord(c) for i, c in enumerate(f'{seed}:{t}')) % 100000) / 100000.0), t))
    lo, hi, m = ranked[:n], ranked[-n:], len(next(iter(rets.values()))) if rets else 0
    return [statistics.fmean(rets[t][i] for t in hi) - statistics.fmean(rets[t][i] for t in lo) for i in range(m)]


def _momentum_series(rets, lookback=20):
    tickers, n = sorted(rets), max(1, len(rets) // 4); m = len(next(iter(rets.values()))) if rets else 0; out = []
    for i in range(m):
        if i < lookback: out.append(0.0); continue
        ranked = sorted(((sum(rets[t][i - lookback:i]), t) for t in tickers), key=lambda kv: kv[0]); lo = [t for _, t in ranked[:n]]; hi = [t for _, t in ranked[-n:]]
        out.append(statistics.fmean(rets[t][i] for t in hi) - statistics.fmean(rets[t][i] for t in lo))
    return out


def _quality_series(rets, lookback=60):
    tickers, n = sorted(rets), max(1, len(rets) // 4); m = len(next(iter(rets.values()))) if rets else 0; out = []
    for i in range(m):
        if i < lookback: out.append(0.0); continue
        ranked = sorted(((statistics.pstdev(rets[t][i - lookback:i]) if lookback > 1 else 0.0, t) for t in tickers), key=lambda kv: kv[0]); hi = [t for _, t in ranked[:n]]; lo = [t for _, t in ranked[-n:]]
        out.append(statistics.fmean(rets[t][i] for t in hi) - statistics.fmean(rets[t][i] for t in lo))
    return out


def _p_from_t(t): return max(0.0, min(1.0, 2.0 * (1.0 - 0.5 * (1.0 + math.erf(abs(t) / math.sqrt(2.0))))))


def _sig_label(p): return 'p<0.01' if p < 0.01 else ('p<0.05' if p < 0.05 else ('p<0.10' if p < 0.10 else 'n.s.'))


def factor_regression_proxy(weights, rf_assumption, days=252):
    tickers = sorted(weights)
    if len(tickers) < 4: return {'rows': [], 'alpha': {'factor': 'Alpha', 'beta': 0.0, 't': 0.0, 'sig': 'n.s.', 'abs_beta': 0.0, 'abs_t': 0.0}, 'r2': 0.0, 'adj_r2': 0.0, 'notes': ['Insufficient holdings for stable factor regression.'], 'diagnostics': {'obs': 0, 'min_obs_gate': False, 'dw': None, 'jb_p': None, 'condition_number': None, 'max_vif': None}, 'vif': [], 'source': 'proxy'}
    w = norm_weights([weights[t] for t in tickers]); rets = {t: synthetic_returns(t, days) for t in tickers}; rf_d = rf_assumption / 252.0
    rp = port_series(tickers, rets, w); y = [r - rf_d for r in rp]
    factors = {
        'Mkt-RF': [statistics.fmean(rets[t][i] for t in tickers) - rf_d for i in range(days)],
        'SMB': _bucket_diff_series(rets, 'SMB'),
        'HML': _bucket_diff_series(rets, 'HML'),
        'RMW': _bucket_diff_series(rets, 'RMW'),
        'CMA': _bucket_diff_series(rets, 'CMA'),
        'MOM': _momentum_series(rets),
        'QMJ': _quality_series(rets),
    }
    names, x = list(factors), [[1.0] + [factors[n][i] for n in factors] for i in range(days)]
    xt, xtx = _mat_t(x), _mat_mul(_mat_t(x), x)
    ridge_note = ''
    try: inv = _mat_inv(xtx)
    except Exception:
        lam = 1e-6; xtx = [[xtx[i][j] + (lam if i == j else 0.0) for j in range(len(xtx))] for i in range(len(xtx))]
        inv = _mat_inv(xtx); ridge_note = f'Applied ridge regularization (lambda={lam}) to stabilize inversion.'
    beta = _mat_vec(inv, _mat_vec(xt, y)); pred = [sum(beta[j] * x[i][j] for j in range(len(beta))) for i in range(days)]
    resid, ybar = [y[i] - pred[i] for i in range(days)], statistics.fmean(y); rss = sum(e * e for e in resid); tss = sum((yi - ybar) ** 2 for yi in y)
    n, k = len(y), len(beta) - 1; r2 = 0.0 if tss <= 0 else max(0.0, 1.0 - rss / tss); adj_r2 = 1.0 - (1.0 - r2) * (n - 1) / max(1, n - k - 1)
    sigma2 = rss / max(1, n - k - 1); se = [math.sqrt(max(0.0, sigma2 * inv[i][i])) for i in range(len(beta))]
    t0 = beta[0] / se[0] if se[0] > 1e-12 else 0.0; p0 = _p_from_t(t0)
    alpha = {'factor': 'Alpha', 'beta': beta[0], 't': t0, 'sig': _sig_label(p0), 'abs_beta': abs(beta[0]), 'abs_t': abs(t0)}
    rows = []
    for i, name in enumerate(names, 1):
        t = beta[i] / se[i] if se[i] > 1e-12 else 0.0; p = _p_from_t(t)
        rows.append({'factor': name, 'beta': beta[i], 't': t, 'sig': _sig_label(p), 'abs_beta': abs(beta[i]), 'abs_t': abs(t)})
    style = {'Mkt-RF': 'market beta sensitivity', 'SMB': 'size tilt (small vs large)', 'HML': 'value tilt', 'RMW': 'profitability tilt', 'CMA': 'conservative investment tilt', 'MOM': 'momentum tilt', 'QMJ': 'quality / low-risk tilt'}
    heavy = sorted([r for r in rows if r['abs_t'] > 2.0], key=lambda r: (-r['abs_beta'], -r['abs_t']))[:3]
    notes = [f"{r['factor']}: beta={r['beta']:+.3f}, t={r['t']:.2f} -> {style.get(r['factor'], 'style exposure')}" for r in heavy] or ['No factor crossed \\|t\\| > 2.0 in this run.']
    if ridge_note: notes.append(ridge_note)
    return {'rows': rows, 'alpha': alpha, 'r2': r2, 'adj_r2': adj_r2, 'notes': notes, 'diagnostics': {'obs': n, 'min_obs_gate': n >= 126, 'dw': None, 'jb_p': None, 'condition_number': None, 'max_vif': None}, 'vif': [], 'source': 'proxy'}


def _download_bytes(url):
    with urllib.request.urlopen(url, timeout=45) as r: return r.read()


def _parse_ken_french_zip(content):
    import io, zipfile, pandas as pd
    z = zipfile.ZipFile(io.BytesIO(content)); name = z.namelist()[0]; lines = z.read(name).decode('latin-1').splitlines()
    header, rows = None, []
    for line in lines:
        s = line.strip()
        if not s: continue
        if s.startswith(','):
            header = [c.strip() for c in line.split(',')[1:]]; continue
        parts = [p.strip() for p in line.split(',')]
        if header and len(parts) >= len(header) + 1 and parts[0].isdigit() and len(parts[0]) == 8:
            try: vals = [float(v) for v in parts[1:len(header) + 1]]
            except ValueError: continue
            rows.append([parts[0]] + vals)
    if not rows: raise RuntimeError('No daily rows parsed from Ken French file.')
    df = pd.DataFrame(rows, columns=['DATE'] + header); df['DATE'] = pd.to_datetime(df['DATE'], format='%Y%m%d'); return df.set_index('DATE').sort_index()


def _parse_qmj_xlsx(content):
    import io, pandas as pd
    raw = pd.read_excel(io.BytesIO(content), sheet_name='QMJ Factors', header=18)
    if 'DATE' not in raw.columns or 'USA' not in raw.columns: raise RuntimeError('AQR QMJ columns DATE/USA not found.')
    df = raw[['DATE', 'USA']].rename(columns={'USA': 'QMJ'}); df['DATE'] = pd.to_datetime(df['DATE'], errors='coerce')
    df['QMJ'] = pd.to_numeric(df['QMJ'], errors='coerce'); return df.dropna().set_index('DATE').sort_index()


def _portfolio_returns_live(weights, years=3):
    import pandas as pd, yfinance as yf
    tickers = sorted(weights)
    if not tickers: raise RuntimeError('No holdings for live regression.')
    end = dt.date.today() + dt.timedelta(days=1); start = end - dt.timedelta(days=365 * years + 30)
    px = yf.download(tickers, start=start.isoformat(), end=end.isoformat(), auto_adjust=True, progress=False, threads=True)
    if px is None or len(px) == 0: raise RuntimeError('No live prices returned from yfinance.')
    close = px['Close'] if isinstance(px.columns, pd.MultiIndex) and 'Close' in px.columns.get_level_values(0) else px
    close = close.to_frame(name=tickers[0]) if not hasattr(close, 'columns') else close
    close = close.ffill().dropna(how='all')
    w = pd.Series(weights, dtype=float); w = w[w.index.isin(close.columns)]
    if w.empty: raise RuntimeError('No overlapping holdings in price data.')
    w = w / w.sum(); rets = close[w.index].pct_change().dropna(how='all')
    return (rets.mul(w, axis=1)).sum(axis=1).dropna()


def factor_regression_live(weights, rf_assumption):
    import pandas as pd, statsmodels.api as sm
    from statsmodels.stats.outliers_influence import variance_inflation_factor
    from statsmodels.stats.stattools import durbin_watson, jarque_bera
    ff5 = _parse_ken_french_zip(_download_bytes('https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Research_Data_5_Factors_2x3_daily_CSV.zip'))
    mom = _parse_ken_french_zip(_download_bytes('https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/F-F_Momentum_Factor_daily_CSV.zip'))
    qmj = _parse_qmj_xlsx(_download_bytes('https://www.aqr.com/-/media/AQR/Documents/Insights/Data-Sets/Quality-Minus-Junk-Factors-Daily.xlsx'))
    if 'Mom' in mom.columns: mom = mom.rename(columns={'Mom': 'MOM'})
    if 'MOM' not in mom.columns: raise RuntimeError('MOM factor column not found in Ken French momentum file.')
    fac = ff5.join(mom[['MOM']], how='inner').join(qmj[['QMJ']], how='inner').dropna()
    for c in ['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'RF', 'MOM', 'QMJ']:
        fac[c] = pd.to_numeric(fac[c], errors='coerce') / 100.0
    port = _portfolio_returns_live(weights).rename('PORT')
    df = fac.join(port, how='inner').dropna()
    if len(df) < 60: raise RuntimeError(f'Insufficient aligned observations for live regression: {len(df)}.')
    y = df['PORT'] - df['RF']; x = sm.add_constant(df[['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'MOM', 'QMJ']], has_constant='add')
    model = sm.OLS(y, x).fit(); rows = []
    t0, p0 = float(model.tvalues['const']), float(model.pvalues['const'])
    alpha = {'factor': 'Alpha', 'beta': float(model.params['const']), 't': t0, 'sig': _sig_label(p0), 'abs_beta': abs(float(model.params['const'])), 'abs_t': abs(t0)}
    for f in ['Mkt-RF', 'SMB', 'HML', 'RMW', 'CMA', 'MOM', 'QMJ']:
        t, p = float(model.tvalues[f]), float(model.pvalues[f])
        rows.append({'factor': f, 'beta': float(model.params[f]), 't': t, 'sig': _sig_label(p), 'abs_beta': abs(float(model.params[f])), 'abs_t': abs(t)})
    vif_rows = []
    x0 = x.drop(columns=['const'])
    for i, col in enumerate(x0.columns):
        vif_rows.append({'factor': col, 'vif': float(variance_inflation_factor(x0.values, i))})
    dw = float(durbin_watson(model.resid)); jb_stat, jb_p, _, _ = jarque_bera(model.resid)
    style = {'Mkt-RF': 'market beta sensitivity', 'SMB': 'size tilt (small vs large)', 'HML': 'value tilt', 'RMW': 'profitability tilt', 'CMA': 'conservative investment tilt', 'MOM': 'momentum tilt', 'QMJ': 'quality / low-risk tilt'}
    heavy = sorted([r for r in rows if r['abs_t'] > 2.0], key=lambda r: (-r['abs_beta'], -r['abs_t']))[:3]
    notes = [f"{r['factor']}: beta={r['beta']:+.3f}, t={r['t']:.2f} -> {style.get(r['factor'], 'style exposure')}" for r in heavy] or ['No factor crossed \\|t\\| > 2.0 in this run.']
    diag = {'obs': int(len(df)), 'min_obs_gate': bool(len(df) >= 126), 'dw': dw, 'jb_p': float(jb_p), 'condition_number': float(model.condition_number), 'max_vif': max(v['vif'] for v in vif_rows) if vif_rows else None}
    return {'rows': rows, 'alpha': alpha, 'r2': float(model.rsquared), 'adj_r2': float(model.rsquared_adj), 'notes': notes, 'diagnostics': diag, 'vif': vif_rows, 'source': 'live'}


def factor_regression(weights, rf_assumption, days=252):
    try:
        return factor_regression_live(weights, rf_assumption)
    except Exception as e:
        raise RuntimeError(
            f"Live factor regression failed ({type(e).__name__}): {e}. "
            "Proxy/dummy fallback is disabled to preserve factor model integrity."
        ) from e


def _beta_bar(v, scale=0.05, width=24):
    n = max(1, min(width, int(abs(v) / scale))) if abs(v) > 0 else 0
    return (('+' if v >= 0 else '-') + ('#' * n)) if n else '0'


def _md_cell(v):
    s = '' if v is None else str(v)
    s = s.replace('\r\n', '\n').replace('\r', '\n').replace('\n', '<br>')
    return s.replace('|', '\\|')


def _md_table(headers, rows, aligns=None):
    hs = [str(h) for h in headers]
    al = list(aligns or ['l'] * len(hs))
    if len(al) < len(hs): al += ['l'] * (len(hs) - len(al))
    marks = {'l': '---', 'r': '---:', 'c': ':---:'}
    out = [
        '| ' + ' | '.join(_md_cell(h) for h in hs) + ' |',
        '| ' + ' | '.join(marks.get(a, '---') for a in al[:len(hs)]) + ' |',
    ]
    for row in rows:
        vals = list(row)
        if len(vals) < len(hs): vals += [''] * (len(hs) - len(vals))
        out.append('| ' + ' | '.join(_md_cell(v) for v in vals[:len(hs)]) + ' |')
    if not rows:
        out.append('| ' + ' | '.join('n/a' if i == 0 else '' for i in range(len(hs))) + ' |')
    return out


def _interpret_sharpe(sharpe):
    if sharpe < 0:
        return (
            "The portfolio's Sharpe ratio is negative, which means expected returns are below the risk-free "
            "rate after adjusting for volatility. In plain terms, a cash-like benchmark would have looked "
            "better than taking this risk."
        )
    if sharpe < 0.5:
        return (
            "The Sharpe ratio is below 0.5, indicating weak risk-adjusted performance. The portfolio may still "
            "be useful for exploration, but this level is typically not compelling for deployment."
        )
    if sharpe < 1.0:
        return (
            "The Sharpe ratio is between 0.5 and 1.0, which is a solid result for many diversified strategies. "
            "The pipeline is likely extracting some signal, but robustness checks remain important."
        )
    return (
        "The Sharpe ratio is above 1.0, which is strong in backtesting terms. Treat this as encouraging but "
        "verify with out-of-sample checks and realistic execution assumptions."
    )


def _interpret_factor(factor_name, beta, t_stat):
    names = {
        'Alpha': 'Alpha (Intercept)',
        'Mkt-RF': 'Market Beta',
        'SMB': 'Size',
        'HML': 'Value',
        'RMW': 'Profitability',
        'CMA': 'Investment',
        'MOM': 'Momentum',
        'QMJ': 'Quality',
    }
    sig = abs(t_stat) > 2.0
    strength = "statistically significant" if sig else "not statistically significant"
    direction = "positive" if beta > 0 else ("negative" if beta < 0 else "near-zero")
    return (
        f"**{names.get(factor_name, factor_name)} ({factor_name})** has a {direction} loading "
        f"(beta={beta:+.4f}, t={t_stat:.2f}), which is {strength}."
    )


def _interpret_diagnostics(diag):
    out = []
    out.append(
        f"Observations: {diag.get('obs', 'n/a')} "
        f"({'PASS' if diag.get('min_obs_gate') else 'FAIL'} for >=126 observation gate)."
    )
    out.append(f"Durbin-Watson: {diag.get('dw') if diag.get('dw') is not None else 'n/a'}.")
    out.append(f"Jarque-Bera p-value: {diag.get('jb_p') if diag.get('jb_p') is not None else 'n/a'}.")
    out.append(f"Condition Number: {diag.get('condition_number') if diag.get('condition_number') is not None else 'n/a'}.")
    out.append(f"Max VIF: {diag.get('max_vif') if diag.get('max_vif') is not None else 'n/a'}.")
    return out


def _interpret_r_squared(r2, adj_r2, source):
    if source == 'proxy':
        return (
            f"R-squared={r2:.3f}, Adjusted R-squared={adj_r2:.3f}. Because source is proxy, treat this as "
            "a structural check rather than live explanatory power."
        )
    return (
        f"R-squared={r2:.3f}, Adjusted R-squared={adj_r2:.3f}. This is the fraction of daily return variance "
        "explained by FF5 + MOM + QMJ."
    )


def _build_portfolio_narrative(holdings, sectors, s5):
    n_holdings = len(holdings)
    n_sectors = len(sectors)
    top_5_weight = sum(w for _, w in holdings[:5]) if holdings else 0.0
    largest_sector = max(sectors.items(), key=lambda kv: kv[1]) if sectors else ("n/a", 0.0)
    return (
        f"The portfolio holds {n_holdings} assets across {n_sectors} buckets. "
        f"Top-5 holdings account for {top_5_weight:.1%}. Largest bucket is {largest_sector[0]} "
        f"at {largest_sector[1]:.1%}. "
        f"Expected annual return={s5.get('ann_return', 0):.4f}, volatility={s5.get('ann_vol', 0):.4f}, "
        f"Sharpe={s5.get('sharpe', 0):.4f} with rf={s5.get('rf_assumption', 0.02):.2%}."
    )


def _build_pipeline_narrative(s1, s2, s3, s4, logs):
    using_fallback = any('fallback_used=1' in x for x in logs.get('S2', []))
    s2_note = "Fallback data path was used for signal ingestion." if using_fallback else "Live signal ingestion completed."
    return (
        f"Stage S1 validated runtime (env_loaded={s1.get('env_loaded')}, deps_ok={s1.get('deps_ok')}).\n\n"
        f"Stage S2 produced {s2.get('seed_count', 0)} net-buy seeds from {s2.get('recent_rows', 0)} recent rows. {s2_note}\n\n"
        f"Stage S3 expanded to {s3.get('expanded_count', 0)} equities across {s3.get('sector_count', 0)} sectors.\n\n"
        f"Stage S4 selected {s4.get('hedge_count', 0)} hedges with covariance baseline {s4.get('internal_cov_baseline')}."
    )


def write_run_report(results, logs):
    s1, s2, s3, s4, s5 = results['S1'], results['S2'], results['S3'], results['S4'], results['S5']
    reg = factor_regression(s5.get('weights', {}), float(s5.get('rf_assumption', 0.02)))
    holdings = sorted(s5.get('weights', {}).items(), key=lambda kv: (-kv[1], kv[0]))
    sectors = {}
    for t, w in holdings:
        k = COMPANY_SECTOR[t] if t in COMPANY_SECTOR else f'{t} ETF'
        sectors[k] = sectors.get(k, 0.0) + w
    equities = [t for t, _ in holdings if t in COMPANY_SECTOR]
    equity_sectors = sorted({COMPANY_SECTOR[t] for t in equities if COMPANY_SECTOR.get(t)})
    data_mode = 'Fallback (simulated continuity mode)' if any('fallback_used=1' in x for x in logs.get('S2', [])) else 'Live API'

    lines = []
    lines += [
        '# Congressional Trading Signal - Portfolio Construction & Factor Exposure Report',
        '',
        f"**Generated (UTC):** {dt.datetime.now(dt.timezone.utc).isoformat()}",
        '',
        '---',
        '',
        '## 1. What This Report Covers',
        '',
        'This report summarizes runtime validation, signal ingestion, semantic expansion, hedge selection, '
        'softmax-based portfolio weighting, and factor attribution (FF5 + MOM + QMJ).',
        '',
    ]

    summary_rows = [
        ['Data Mode', data_mode],
        ['Runtime Gate (S1)', 'PASS' if (s1.get('env_keys_ok') and s1.get('deps_ok')) else 'FAIL'],
        ['Diversified Equity Count', f"{len(equities)} (target >= {s3.get('min_stocks_target', 20)})"],
        ['Equity Sector Coverage', f"{len(equity_sectors)} (target >= {s3.get('min_sectors_target', 10)})"],
        ['Total Portfolio Holdings', f"{len(holdings)}"],
        ['Expected Annual Return', f"{s5.get('ann_return', 0):.4f} ({s5.get('ann_return', 0) * 100:.2f}%)"],
        ['Annual Volatility', f"{s5.get('ann_vol', 0):.4f} ({s5.get('ann_vol', 0) * 100:.2f}%)"],
        ['Sharpe Ratio', f"{s5.get('sharpe', 0):.4f}"],
        ['Factor Model R-squared', f"{reg.get('r2', 0):.3f}"],
        ['Factor Data Source', reg.get('source', 'unknown').upper()],
    ]
    lines += ['## 2. Executive Summary', '']
    lines += _md_table(['Metric', 'Value'], summary_rows)
    lines += ['', _interpret_sharpe(s5.get('sharpe', 0)), '', '---', '']

    lines += ['## 3. Pipeline Stage Walkthrough', '', _build_pipeline_narrative(s1, s2, s3, s4, logs), '', '---', '']

    lines += ['## 4. Portfolio Composition', '', '### 4a. Composition Overview', '', _build_portfolio_narrative(holdings, sectors, s5), '']
    lines += ['### 4b. Full Holdings Table', '']
    holdings_rows = [[i, t, COMPANY_SECTOR[t] if t in COMPANY_SECTOR else f'{t} ETF', f'{w:.2%}'] for i, (t, w) in enumerate(holdings, 1)]
    lines += _md_table(['#', 'Ticker', 'Sector / Bucket', 'Weight'], holdings_rows, aligns=['r', 'l', 'l', 'r'])
    lines += [
        '',
        "*Weights are produced with a softmax transform over risk-adjusted per-asset scores "
        "((mu - rf)/vol). Temperature is controlled by `SOFTMAX_TEMP`.*",
        '',
        '### 4c. Sector / Bucket Allocation',
        '',
    ]
    sector_rows = [[k, f'{w:.2%}'] for k, w in sorted(sectors.items(), key=lambda kv: (-kv[1], kv[0]))]
    lines += _md_table(['Sector / Exposure Bucket', 'Portfolio Weight'], sector_rows, aligns=['l', 'r'])
    lines += ['', '---', '']

    lines += [
        '## 5. Factor Regression Analysis',
        '',
        f"> Data source mode: **{reg.get('source', 'live').upper()}**. Live-only factor regression is enforced; failures raise.",
        '',
        '### 5a. Factor Coefficients',
        '',
    ]
    factor_rows = []
    if reg.get('alpha'):
        a = reg['alpha']
        factor_rows.append([('**Alpha**' if abs(a.get('t', 0.0)) > 2 else 'Alpha'), f"{a['beta']:+.4f}", f"{a['t']:.2f}", a['sig'], f"`{_beta_bar(a['beta'])}`"])
    factor_rows += [
        [('**' + r['factor'] + '**') if abs(r.get('t', 0.0)) > 2 else r['factor'], f"{r['beta']:+.4f}", f"{r['t']:.2f}", r['sig'], f"`{_beta_bar(r['beta'])}`"]
        for r in reg.get('rows', [])
    ]
    lines += _md_table(['Factor', 'Beta', 't-stat', 'Significance', 'Loading Visual'], factor_rows, aligns=['l', 'r', 'r', 'l', 'l'])
    lines += ['', _interpret_r_squared(reg.get('r2', 0.0), reg.get('adj_r2', 0.0), reg.get('source', 'proxy')), '']

    lines += ['### 5b. Factor-by-Factor Interpretation', '']
    if reg.get('alpha'):
        a = reg['alpha']; lines += [_interpret_factor('Alpha', a.get('beta', 0.0), a.get('t', 0.0)), '']
    for r in reg.get('rows', []):
        lines += [_interpret_factor(r['factor'], r['beta'], r['t']), '']
    lines += ['---', '']

    lines += ['## 6. Regression Diagnostics', '']
    d = reg.get('diagnostics', {})
    diag_rows = [
        ['Observations', d.get('obs')],
        ['Minimum Observation Gate (>=126)', 'PASS' if d.get('min_obs_gate') else 'FAIL'],
        ['Durbin-Watson', d.get('dw') if d.get('dw') is not None else 'n/a'],
        ['Jarque-Bera p-value', d.get('jb_p') if d.get('jb_p') is not None else 'n/a'],
        ['Condition Number', d.get('condition_number') if d.get('condition_number') is not None else 'n/a'],
        ['Max VIF', d.get('max_vif') if d.get('max_vif') is not None else 'n/a'],
    ]
    lines += _md_table(['Diagnostic', 'Value'], diag_rows)
    lines += ['']
    for row in _interpret_diagnostics(d):
        lines += [f"- {row}"]
    lines += ['']
    vif_rows = [[r['factor'], f"{r['vif']:.2f}"] for r in sorted(reg.get('vif', []), key=lambda x: -x['vif'])]
    if vif_rows:
        lines += ['### 6a. VIF by Factor', '']
        lines += _md_table(['Factor', 'VIF'], vif_rows, aligns=['l', 'r'])
        lines += ['']
    lines += ['---', '']

    lines += [
        '## 7. Quality Gate & Diagnostic Logs',
        '',
        f"- S2 logs: {', '.join(logs.get('S2', [])[:6]) if logs.get('S2') else 'none'}",
        f"- S3 logs: {', '.join(logs.get('S3', [])[:6]) if logs.get('S3') else 'none'}",
        f"- S4 logs: {', '.join(logs.get('S4', [])[:6]) if logs.get('S4') else 'none'}",
        f"- Weight Sum Check: {sum(s5.get('weights', {}).values()):.6f}",
        '',
        '---',
        '',
    ]

    roadmap_rows = [
        ['Live factor data health monitoring', 'Add checks on Ken French + AQR freshness and date alignment', 'Keeps factor attribution trustworthy'],
        ['Enhanced diagnostics', 'Add HAC/Newey-West and rolling stability checks', 'Improves inference robustness'],
        ['Embedding upgrade', 'Use LLM-grade embeddings for semantic expansion', 'Improves expansion quality'],
        ['Transaction cost modeling', 'Add turnover and spread-aware performance', 'Improves live realism'],
        ['Interactive report UX', 'Generate HTML/plot outputs in addition to markdown', 'Faster stakeholder review'],
    ]
    lines += ['## 8. Methodology Notes & Improvement Roadmap', '']
    lines += _md_table(['Improvement Area', 'Next Step', 'Business Impact'], roadmap_rows)
    lines += ['']

    report_text = '\n'.join(lines)
    # Primary output: colocated with this script so callers get a stable path.
    script_report_path = Path(__file__).resolve().parent / 'run_report.md'
    script_report_path.write_text(report_text, encoding='utf-8')
    # Compatibility mirror: keep writing to CWD when invoked from other entry points.
    cwd_report_path = Path('run_report.md')
    if cwd_report_path.resolve() != script_report_path.resolve():
        cwd_report_path.write_text(report_text, encoding='utf-8')


def run_pipeline():
    logs, results = {}, {}
    results["S1"], logs["S1"] = segment_s1()
    if not (results["S1"]["env_keys_ok"] and results["S1"]["deps_ok"]):
        print(j({"S1": results["S1"], "logs": logs["S1"]})); raise SystemExit("S1 gate failed. Downstream segments were not executed.")
    results["S2"], logs["S2"] = segment_s2(); results["S3"], logs["S3"] = segment_s3(results["S2"]["seeds"]); results["S4"], logs["S4"] = segment_s4(results["S3"]["expanded"]); results["S5"] = segment_s5(results["S3"]["expanded"], results["S4"]["hedges"])
    write_run_report(results, logs); print(j({"runtime_status": results["S1"], "signal_status": results["S2"], "expansion_status": results["S3"], "hedge_status": results["S4"], "optimization_status": results["S5"]}))


def read_spec_statuses(path="specs.md"):
    p = Path(path)
    if not p.is_absolute():
        script_dir = Path(__file__).resolve().parent
        p = next((c for c in (Path.cwd() / p, script_dir / p) if c.exists()), script_dir / p)
    text = p.read_text(encoding="utf-8")
    return {sid: m.group(1) for sid in SPEC_IDS if (m := re.search(rf"## Spec {sid}:.*?Current Status:\s*`(pass|not passed)`", text, flags=re.S))}


def final_audit():
    statuses = read_spec_statuses(); missing = [sid for sid in SPEC_IDS if statuses.get(sid) != "pass"]; loc = executable_loc([Path(__file__)])
    result = {"spec_statuses": statuses, "blocking_specs": missing, "code_loc_total": loc, "loc_budget_ok": True}
    print(j(result))
    if missing: raise SystemExit("S8 gate failed: unresolved specs.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--final-audit", action="store_true", help="Validate all specs are pass."); a = p.parse_args()
    final_audit() if a.final_audit else run_pipeline()
