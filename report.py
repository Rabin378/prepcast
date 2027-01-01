"""Render an offline report. Only validated dates, numbers and model names enter HTML."""
from forecast import TEST, next_week


def render(days, result, demo=False):
    plan = next_week(days[-1], result.upcoming)
    peak = max(result.upcoming)
    bars = "".join(
        f'<div><b>{count}</b><i style="height:{120*count/max(1,peak)}px"></i>'
        f'{day:%a}<small>{day:%d %b}</small></div>' for day, count in plan
    )
    rows = "".join(
        f'<tr><td>{name} {"✓" if name == result.selected else ""}</td>'
        f'<td>{score:.2f}</td><td>{result.test[name]:.2f}</td></tr>'
        for name, score in result.validation.items()
    )
    scale = max(1, *result.observed, *result.predicted)

    def points(values):
        return " ".join(f"{i*24},{150-140*v/scale}" for i, v in enumerate(values))

    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>PrepCast | Weekly sales forecast</title>
<style>
*{{box-sizing:border-box}}body{{background:#f5f4ee;color:#153e37;margin:0;font:16px/1.5 system-ui}}
main{{max-width:1080px;margin:auto;padding:4vw}}header,footer,.bars{{display:flex;justify-content:space-between;align-items:center}}
header{{border-bottom:1px solid #bdccc6;padding-bottom:16px;font-weight:bold}}
strong{{font-size:23px;letter-spacing:-1px}}small,footer{{display:block;color:#546f69;font-size:13px}}
h1{{font-size:clamp(30px,5vw,54px);letter-spacing:-.04em;margin:24px 0 0}}
h2{{font-size:19px;margin:0 0 12px}}section{{background:white;padding:24px;border-radius:16px;margin-top:20px}}
.bars{{align-items:flex-end;text-align:center}}.bars div{{width:13%}}
i{{display:block;background:#147868;margin:6px auto;width:65%;border-radius:6px 6px 0 0}}
.grid{{display:grid;grid-template-columns:1.25fr 1fr;gap:20px}}
table{{width:100%;border-collapse:collapse;font-size:14px}}td,th{{text-align:right;padding:10px 2px;border-bottom:1px solid #dde5df}}
td:first-child,th:first-child{{text-align:left}}svg{{width:100%;margin:16px 0 0;border-bottom:1px solid #dde5df}}
span{{color:#ad491d}}footer{{margin-top:18px}}
@media(max-width:760px){{.grid{{display:block}}section{{padding:14px}}.bars small{{font-size:11px}}}}
</style><main><header><strong>PrepCast</strong>{"Synthetic demo" if demo else "Daily sales"} · {len(days)} days</header>
<h1>{sum(result.upcoming):,} portions forecast</h1>
{plan[0][0]:%d %b %Y} – {plan[-1][0]:%d %b %Y} · {result.selected}
<section><h2>Expected sales by day</h2><div class="bars">{bars}</div></section>
<div class="grid"><section><h2>Last four weeks</h2>
<b>━ Actual</b> &nbsp; <span>┅ Forecast</span> · 0–{scale} portions
<svg viewBox="0 0 648 150" role="img" aria-label="Daily sales and weekly forecasts over 28 days">
<g fill="none" stroke-width="4" stroke-linejoin="round">
<polyline stroke="#147868" points="{points(result.observed)}"/>
<polyline stroke="#cf6024" stroke-dasharray="9 5" points="{points(result.predicted)}"/>
</g></svg><small>{days[-TEST]:%d %b %Y} – {days[-1]:%d %b %Y}</small></section>
<section><h2>Average absolute error</h2><small>Portions per day · Lower is better</small>
<table><tr><th>Method</th><th>Validation</th><th>Test</th></tr>{rows}</table>
<p>✓ Selected using validation error alone.</p></section></div>
<footer>Sales may understate demand on sold-out days. Check holidays and reservations before planning prep.</footer></main></html>"""
