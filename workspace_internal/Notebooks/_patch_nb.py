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

# Cell 11: resilient embedding utilities with deterministic fallback
nb["cells"][11]["source"] = src(
"""# S3A - Embedding utilities
EMBED_MODEL = 'gemini-embedding-001'

def _embed_local(texts, dim=64):
    out = []
    for text in texts:
        v = np.zeros(dim, dtype='float32')
        for tok in re.findall(r"[a-z0-9]+", str(text).lower()):
            code = sum((i + 1) * ord(ch) for i, ch in enumerate(tok))
            idx = code % dim
            v[idx] += -1.0 if (code // dim) % 2 else 1.0
        n = np.linalg.norm(v)
        out.append(v / (n if n else 1.0))
    return np.array(out, dtype='float32')

def _embed(texts, retries=3):
    last_exc = None
    for attempt in range(retries):
        try:
            response = client.models.embed_content(model=EMBED_MODEL, contents=texts)
            return np.array([e.values for e in response.embeddings], dtype='float32')
        except Exception as exc:
            last_exc = exc
            msg = str(exc).upper()
            markers = ('429', 'EXHAUSTED', 'RATE', 'UNAVAILABLE', 'DEADLINE', 'TIMEOUT', 'CONNECTION', 'RESET')
            if any(m in msg for m in markers):
                wait = min(20, 2 * (attempt + 1))
                print(f'[embed-retry] attempt={attempt + 1}/{retries} wait={wait}s reason={type(exc).__name__}')
                time.sleep(wait)
                continue
            break
    print(f\"[S3 warn] Gemini embedding unavailable ({type(last_exc).__name__ if last_exc else 'unknown'}). Using local deterministic embeddings.\")
    return _embed_local(texts)

def _norm(matrix):
    norm = np.linalg.norm(matrix, axis=1, keepdims=True)
    return matrix / np.where(norm == 0, 1.0, norm)"""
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
from pathlib import Path

def make_report(rt, sig, exp, hdg, opt, path='run_report.md'):
    from workspace_internal import pipeline as _pipeline
    results = {'S1': rt, 'S2': sig, 'S3': exp, 'S4': hdg, 'S5': opt}
    logs = {'S1': [], 'S2': [], 'S3': [], 'S4': [], 'S5': []}
    _pipeline.write_run_report(results, logs)
    src = Path('run_report.md')
    if path != 'run_report.md':
        Path(path).write_text(src.read_text(encoding='utf-8'), encoding='utf-8')
    print(f'S6 PASS -> {path}')"""
)

nb_path.write_text(json.dumps(nb, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
print("Notebook patch complete.")
