"""reports/dashboard.html template: hand-built SVG, no libraries, light + dark themes."""

TEMPLATE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Merchandise Store Funnel</title>
<style>
:root { color-scheme: light; --page:#f9f9f7; --surface:#fcfcfb; --ink:#0b0b0b; --ink-2:#52514e; --muted:#898781;
  --grid:#e1e0d9; --axis:#c3c2b7; --ring:rgba(11,11,11,.10); --s1:#2a78d6; --s2:#eb6834; --wash:rgba(42,120,214,.10);
  --q1:#cde2fb; --q2:#9ec5f4; --q3:#6da7ec; --q4:#3987e5; --q5:#256abf; --q6:#184f95; --q7:#0d366b; --neutral:#f0efec; }
@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { color-scheme: dark; --page:#0d0d0d; --surface:#1a1a19;
  --ink:#f0efec; --ink-2:#c3c2b7; --muted:#898781; --grid:#2c2c2a; --axis:#383835; --ring:rgba(255,255,255,.10);
  --s1:#3987e5; --s2:#d95926; --wash:rgba(57,135,229,.14); --q1:#0d366b; --q2:#104281; --q3:#184f95; --q4:#256abf;
  --q5:#3987e5; --q6:#6da7ec; --q7:#9ec5f4; --neutral:#383835; } }
:root[data-theme="dark"] { color-scheme: dark; --page:#0d0d0d; --surface:#1a1a19; --ink:#f0efec; --ink-2:#c3c2b7; --muted:#898781;
  --grid:#2c2c2a; --axis:#383835; --ring:rgba(255,255,255,.10); --s1:#3987e5; --s2:#d95926; --wash:rgba(57,135,229,.14);
  --q1:#0d366b; --q2:#104281; --q3:#184f95; --q4:#256abf; --q5:#3987e5; --q6:#6da7ec; --q7:#9ec5f4; --neutral:#383835; }
* { box-sizing:border-box; }
body { margin:0; background:var(--page); color:var(--ink); font:15px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif; }
main { max-width:1120px; margin:0 auto; padding:36px 16px 64px; }
.kicker { font-size:12px; letter-spacing:.08em; text-transform:uppercase; color:var(--muted); margin:0 0 8px; }
h1 { font-size:clamp(28px,4.6vw,44px); line-height:1.08; margin:0 0 12px; letter-spacing:-.02em; max-width:20ch; }
.dek { color:var(--ink-2); max-width:66ch; margin:0 0 26px; font-size:16px; }
h2 { font-size:21px; margin:0 0 4px; } .sub { color:var(--ink-2); margin:0 0 14px; max-width:72ch; }
section { margin-top:40px; }
.card { background:var(--surface); border:1px solid var(--ring); border-radius:14px; padding:18px; }
.hero { display:flex; gap:28px; align-items:flex-end; flex-wrap:wrap; }
.hero-num { font-size:clamp(60px,11vw,108px); font-weight:700; line-height:.9; letter-spacing:-.04em; }
.hero-text { font-size:18px; max-width:38ch; padding-bottom:6px; }
.tiles { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:12px; margin-top:22px; }
.tile { background:var(--surface); border:1px solid var(--ring); border-radius:10px; padding:12px 14px; }
.tile .label { font-size:13px; color:var(--ink-2); } .tile .value { font-size:24px; font-weight:600; margin-top:2px; }
.chips { display:flex; flex-wrap:wrap; gap:6px; margin:0 0 12px; align-items:center; }
.chips .lead { font-size:13px; color:var(--ink-2); margin-right:4px; }
.chip { font:inherit; font-size:13px; padding:5px 12px; border-radius:999px; cursor:pointer; border:1px solid var(--ring);
  background:var(--surface); color:var(--ink); }
.chip:hover { background:var(--wash); } .chip[aria-pressed="true"] { background:var(--ink); color:var(--page); border-color:var(--ink); }
.chip:focus-visible { outline:2px solid var(--ink); outline-offset:2px; }
.grid2 { display:grid; grid-template-columns:1fr 1fr; gap:16px; align-items:start; }
.callout { border-left:3px solid var(--s1); padding:4px 0 4px 12px; margin:14px 0 0; color:var(--ink); }
svg { display:block; width:100%; height:auto; overflow:visible; }
svg text { font-family:system-ui,-apple-system,"Segoe UI",sans-serif; fill:var(--ink-2); }
.legend { display:flex; flex-wrap:wrap; gap:4px 14px; font-size:12px; color:var(--ink-2); margin-top:8px; }
.legend span { display:inline-flex; align-items:center; gap:6px; } .legend i { width:14px; height:10px; border-radius:2px; display:inline-block; }
#tip { position:fixed; pointer-events:none; z-index:10; background:var(--surface); color:var(--ink); border:1px solid var(--ring);
  border-radius:8px; padding:8px 10px; font-size:13px; box-shadow:0 6px 20px rgba(0,0,0,.18); display:none; min-width:150px; }
#tip .v { font-size:17px; font-weight:650; } #tip .s { color:var(--ink-2); }
details { margin-top:40px; } summary { cursor:pointer; color:var(--ink-2); }
table { border-collapse:collapse; width:100%; font-size:13px; margin-top:10px; }
th, td { text-align:right; padding:6px 8px; border-bottom:1px solid var(--grid); font-variant-numeric:tabular-nums; }
th:first-child, td:first-child { text-align:left; } th { color:var(--ink-2); }
footer { margin-top:44px; color:var(--muted); font-size:13px; max-width:80ch; }
@media (max-width:820px) { .tiles { grid-template-columns:repeat(2,minmax(0,1fr)); } .grid2 { grid-template-columns:1fr; } }
</style></head>
<body><main>
<p class="kicker" id="kicker"></p>
<h1>The usual funnel says this store loses its buyers. Many of them come back.</h1>
<p class="dek">Three months of the Google Merchandise Store's Google Analytics 4 data. Measured one visit at a time, as this data
usually is, a third of buyers look like abandoned carts. Following each shopper instead changes the numbers, when to send a reminder,
and which fixes can even be tested.</p>
<div class="card"><div class="hero"><div class="hero-num" id="heroNum"></div><div class="hero-text" id="heroText"></div></div>
  <div class="tiles" id="tiles"></div></div>

<section><h2>The usual funnel undercounts buyers</h2>
  <p class="sub">The same question, "how many carts become a purchase?", measured two ways. Per visit is how this data is usually analysed;
  per shopper follows each person across visits for 21 days.</p>
  <div class="grid2">
    <div class="card"><svg id="vsChart" role="img" aria-label="Cart to purchase, per visit versus per shopper"></svg>
      <p class="callout" id="vsCallout"></p></div>
    <div class="card"><h2 style="font-size:16px">On which visit do new shoppers first buy?</h2>
      <svg id="visits" role="img" aria-label="Visit number of first purchase"></svg></div>
  </div></section>

<section><h2>When should the cart reminder go out?</h2>
  <p class="sub">Shoppers who left with items in their cart and came back to buy within 21 days: how many were back on their own after each wait.
  Drag the slider to choose when a reminder would be sent.</p>
  <div class="card">
    <label for="remind" style="font-size:13px;color:var(--ink-2)">Send the reminder after <b id="remindLabel" style="color:var(--ink)"></b></label>
    <input id="remind" type="range" min="0" max="11" step="1" value="4" style="width:100%;margin:6px 0 4px">
    <svg id="curve" role="img" aria-label="Share of returning shoppers back after each wait"></svg>
    <p class="callout" id="remindCallout"></p></div></section>

<section><h2>Which recommendations can actually be tested?</h2>
  <p class="sub">An A/B test can only confirm a change bigger than its smallest detectable effect, which depends on traffic and test length.
  Pick a recommendation and a test length.</p>
  <div class="chips" id="testChips" role="group" aria-label="Recommendation"><span class="lead">Recommendation</span></div>
  <div class="card">
    <label for="weeks" style="font-size:13px;color:var(--ink-2)">Test length: <b id="weeksLabel" style="color:var(--ink)"></b></label>
    <input id="weeks" type="range" min="1" max="26" step="1" value="4" style="width:100%;margin:6px 0 4px">
    <svg id="power" role="img" aria-label="Smallest detectable change by test length"></svg>
    <p class="callout" id="powerCallout"></p></div></section>

<section><h2>The funnel</h2>
  <p class="sub">Sessions that reached each step having passed every step before it. The red figure is how many were lost at that step.</p>
  <div class="chips" id="devChips" role="group" aria-label="Device"><span class="lead">Device</span></div>
  <div class="card"><svg id="funnel" role="img" aria-label="Checkout funnel"></svg></div></section>

<section><h2>Who converts</h2>
  <p class="sub">Share of sessions that purchased. Dot: the rate. Line: its 95% confidence interval; when two lines don't overlap, the difference is real.</p>
  <div class="grid2">
    <div class="card"><h2 style="font-size:16px">By device</h2><svg id="segDevice" role="img" aria-label="Conversion by device"></svg></div>
    <div class="card"><h2 style="font-size:16px">New vs returning</h2><svg id="segNew" role="img" aria-label="Conversion new vs returning"></svg></div>
    <div class="card"><h2 style="font-size:16px">By first-touch channel</h2><svg id="segChannel" role="img" aria-label="Conversion by channel"></svg></div>
    <div class="card"><h2 style="font-size:16px">Top 10 countries by sessions</h2><svg id="segCountry" role="img" aria-label="Conversion by country"></svg></div>
  </div>
  <p class="callout" id="mobileCallout"></p></section>

<section><h2>Three months, day by day</h2>
  <p class="sub">Two separate charts, one scale each: how many came, and what share bought.</p>
  <div class="card"><svg id="dailySessions" role="img" aria-label="Sessions per day"></svg>
    <svg id="dailyConv" role="img" aria-label="Conversion per day" style="margin-top:18px"></svg></div></section>

<section class="grid2">
  <div><h2>Do new visitors come back?</h2><p class="sub">Share of each week's new users who visited again N weeks later.</p>
    <div class="card"><svg id="cohorts" role="img" aria-label="Weekly retention of new users"></svg><div class="legend" id="cohortLegend"></div></div></div>
  <div><h2>What sells</h2><p class="sub">Purchase revenue by product category.</p>
    <div class="card"><svg id="cats" role="img" aria-label="Revenue by product category"></svg></div></div>
</section>

<section><h2>What the data can't tell us</h2><div class="card" id="quality"></div></section>
<details><summary>Show the data as tables</summary><div id="tables"></div></details>
<footer>Source: Google Analytics 4 obfuscated sample e-commerce dataset (bigquery-public-data.ga4_obfuscated_sample_ecommerce),
Google Merchandise Store, Nov 2020 – Jan 2021. Session = user + ga_session_id. Channel = the user's first-touch source.
Intervals: Wilson 95%. Comparisons are observational, not experiments.</footer>
</main><div id="tip" role="status"></div>
<script id="data" type="application/json">__DATA__</script>
<script>
const R = JSON.parse(document.getElementById("data").textContent);
const NS = "http://www.w3.org/2000/svg", tip = document.getElementById("tip");
const el = (t, a, p) => { const e = document.createElementNS(NS, t); for (const k in a) e.setAttribute(k, a[k]); if (p) p.appendChild(e); return e; };
const tx = (p, x, y, s, a = {}) => { const t = el("text", Object.assign({x, y, "font-size": 11}, a), p); t.textContent = s; return t; };
const fmt = n => Number(n).toLocaleString("en-US");
const pct = (x, d = 1) => (100 * x).toFixed(d) + "%";
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
function show(e, rows) { tip.replaceChildren(); rows.forEach(([c, s]) => { const d = document.createElement("div"); if (c) d.className = c;
  d.textContent = s; tip.appendChild(d); }); tip.style.display = "block"; const r = tip.getBoundingClientRect();
  let x = e.clientX + 14, y = e.clientY + 14; if (x + r.width > innerWidth - 8) x = e.clientX - r.width - 14;
  if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 14; tip.style.left = x + "px"; tip.style.top = y + "px"; }
const hide = () => tip.style.display = "none";
// never lay out narrower than a phone, even if the page is measured while hidden (0 px)
const width = id => Math.max(300, document.getElementById(id).parentElement.clientWidth - 36);

let device = "all";
function head() {
  const o = R.overview;
  document.getElementById("kicker").textContent = `Google Merchandise Store · ${o.first_day} – ${o.last_day}`;
  document.getElementById("heroNum").textContent = pct(o.conversion, 2);
  document.getElementById("heroText").textContent = `of ${fmt(o.sessions)} sessions ended in a purchase: ${fmt(o.purchasing_sessions)} buying sessions, ${"$" + fmt(Math.round(o.revenue_usd))} in revenue.`;
  const tiles = [["Users", fmt(o.users)], ["Revenue per session", "$" + o.revenue_per_session.toFixed(2)],
                 ["Average order (per buying session)", "$" + fmt(Math.round(o.aov))], ["Engaged sessions", pct(o.engagement_rate)]];
  document.getElementById("tiles").replaceChildren(...tiles.map(([l, v]) => { const d = document.createElement("div"); d.className = "tile";
    const a = document.createElement("div"); a.className = "label"; a.textContent = l; const b = document.createElement("div"); b.className = "value"; b.textContent = v;
    d.append(a, b); return d; }));
  const C = document.getElementById("devChips");
  [["all", "All"], ["desktop", "Desktop"], ["mobile", "Mobile"], ["tablet", "Tablet"]].forEach(([k, lab]) => {
    if (k !== "all" && !R.funnel_by_device[k]) return;
    const b = document.createElement("button"); b.className = "chip"; b.type = "button"; b.textContent = lab; b.dataset.k = k;
    b.setAttribute("aria-pressed", String(k === device));
    b.addEventListener("click", () => { device = k; C.querySelectorAll(".chip").forEach(c => c.setAttribute("aria-pressed", String(c.dataset.k === k))); funnel(); });
    C.appendChild(b); });
}

function funnel() {
  const svg = document.getElementById("funnel"); svg.replaceChildren();
  const F = device === "all" ? R.funnel : R.funnel_by_device[device];
  const base = device === "all" ? R.overview.sessions : (R.device.find(d => d.segment === device) || {}).sessions;
  const steps = [{step: "Sessions", closed: base, drop_off: 0, step_conversion: 1}, ...F];
  const W = width("funnel"), narrow = W < 560, lw = narrow ? 104 : 150, rw = narrow ? 90 : 130, rh = 46, H = steps.length * rh + 26;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const X = v => (W - lw - rw) * Math.sqrt(v / base);        // sqrt scale so the late steps stay visible
  if (narrow) {                      // phone: label line above each bar, numbers after it
    const rh2 = 58; svg.setAttribute("viewBox", `0 0 ${W} ${steps.length * rh2 + 26}`);
    const Xn = v => (W - 96) * Math.sqrt(v / base);
    steps.forEach((s, i) => { const y = i * rh2 + 4, h = 20, bw = Math.max(3, Xn(s.closed));
      tx(svg, 0, y + 10, s.step, {"font-size": 12, "font-weight": 600, style: "fill:var(--ink)"});
      if (i > 0) tx(svg, W, y + 10, "−" + fmt(s.drop_off) + " (" + pct(1 - s.step_conversion, 0) + " lost)", {"text-anchor": "end", "font-size": 10.5, style: "fill:" + css("--s2")});
      el("path", {d: `M0,${y + 18} h${bw - 4} a4,4 0 0 1 4,4 v${h - 8} a4,4 0 0 1 -4,4 h${-(bw - 4)} z`, fill: css("--s1"), "fill-opacity": i === 0 ? 0.35 : 1}, svg);
      tx(svg, bw + 6, y + 18 + h / 2, fmt(s.closed) + " · " + pct(s.closed / base, 2), {"dominant-baseline": "central", "font-size": 11, style: "fill:var(--ink);font-variant-numeric:tabular-nums"});
      const hit = el("rect", {x: 0, y, width: W, height: rh2, fill: "transparent"}, svg);
      hit.addEventListener("pointermove", e => show(e, [["v", fmt(s.closed) + " sessions"], ["s", s.step]])); hit.addEventListener("pointerleave", hide); });
    tx(svg, 0, steps.length * rh2 + 20, "bar length: square-root scale", {"font-size": 9.5, style: "fill:var(--muted)"});
    return;
  }
  steps.forEach((s, i) => { const y = i * rh + 6, h = 26, bw = Math.max(3, X(s.closed));
    tx(svg, lw - 10, y + h / 2, s.step, {"text-anchor": "end", "dominant-baseline": "central", "font-size": narrow ? 11 : 13, style: "fill:var(--ink)"});
    el("path", {d: `M${lw},${y} h${bw - 4} a4,4 0 0 1 4,4 v${h - 8} a4,4 0 0 1 -4,4 h${-(bw - 4)} z`, fill: css("--s1"), "fill-opacity": i === 0 ? 0.35 : 1}, svg);
    tx(svg, lw + bw + 8, y + h / 2 - 7, fmt(s.closed), {"dominant-baseline": "central", "font-size": 13, "font-weight": 650, style: "fill:var(--ink);font-variant-numeric:tabular-nums"});
    tx(svg, lw + bw + 8, y + h / 2 + 9, pct(s.closed / base, 2) + " of sessions", {"dominant-baseline": "central", "font-size": 10.5});
    if (i > 0) tx(svg, W, y + h / 2, "−" + fmt(s.drop_off) + "  (" + pct(1 - s.step_conversion, 0) + " lost)", {"text-anchor": "end", "dominant-baseline": "central", "font-size": 11, style: "fill:" + css("--s2")});
    const hit = el("rect", {x: 0, y: y - 6, width: W, height: rh, fill: "transparent"}, svg);
    hit.addEventListener("pointermove", e => show(e, [["v", fmt(s.closed) + " sessions"], ["s", s.step],
      ["s", i ? pct(s.step_conversion) + " of the previous step continued" : "all sessions" + (device === "all" ? "" : " on " + device)]]));
    hit.addEventListener("pointerleave", hide); });
  tx(svg, lw, H - 6, "bar length: square-root scale, so the small final steps stay visible", {"font-size": 9.5, style: "fill:var(--muted)"});
}

function segChart(id, rows, label = r => r.segment) {
  const svg = document.getElementById(id); svg.replaceChildren();
  const W = width(id), rh = 30, top = 4, H = top + rows.length * rh + 22;
  const probe = tx(svg, 0, 0, "", {"font-size": 12}); let longest = 0;
  rows.forEach(r => { probe.textContent = label(r); longest = Math.max(longest, probe.getBBox().width); }); probe.remove();
  const lw = Math.min(W * 0.48, longest + 14);
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const max = Math.max(...rows.map(r => r.ci[1])) * 1.08 || 0.01, X = v => lw + (W - lw - 50) * v / max;
  const plotW = W - lw - 50;
  const step = [0.0025, 0.005, 0.01, 0.02, 0.05, 0.1].find(s => plotW * s / max >= 46) || 0.1;
  for (let v = 0; v <= max; v += step) { el("line", {x1: X(v), x2: X(v), y1: top, y2: top + rows.length * rh, stroke: css(v ? "--grid" : "--axis")}, svg);
    tx(svg, X(v), H - 4, pct(v, step < 0.005 ? 2 : 1), {"text-anchor": "middle", "font-size": 9.5, style: "fill:var(--muted)"}); }
  rows.forEach((r, i) => { const y = top + i * rh + rh / 2;
    tx(svg, lw - 8, y, label(r), {"text-anchor": "end", "dominant-baseline": "central", "font-size": 12, style: "fill:var(--ink)"});
    el("line", {x1: X(r.ci[0]), x2: X(r.ci[1]), y1: y, y2: y, stroke: css("--s1"), "stroke-width": 2, "stroke-linecap": "round"}, svg);
    el("circle", {cx: X(r.conversion), cy: y, r: 5, fill: css("--s1"), stroke: css("--surface"), "stroke-width": 2}, svg);
    tx(svg, X(r.ci[1]) + 6, y, pct(r.conversion, 2), {"dominant-baseline": "central", "font-size": 11, style: "font-variant-numeric:tabular-nums"});
    const hit = el("rect", {x: 0, y: y - rh / 2, width: W, height: rh, fill: "transparent"}, svg);
    hit.addEventListener("pointermove", e => show(e, [["v", pct(r.conversion, 2) + " convert"], ["s", label(r) + " · " + fmt(r.sessions) + " sessions"],
      ["s", "95% CI " + pct(r.ci[0], 2) + " – " + pct(r.ci[1], 2)], ["s", "$" + r.revenue_per_session.toFixed(2) + " revenue per session"]]));
    hit.addEventListener("pointerleave", hide); });
}

function daily(id, key, fmtv, label) {
  const svg = document.getElementById(id); svg.replaceChildren();
  const D = R.daily, W = width(id), H = 186, l = 48, r = 10, t = 34, b = 22;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const max = Math.max(...D.map(d => d[key])) * 1.1, X = i => l + i * (W - l - r) / (D.length - 1), Y = v => t + (1 - v / max) * (H - t - b);
  for (let k = 0; k <= 3; k++) { const v = max * k / 3; el("line", {x1: l, x2: W - r, y1: Y(v), y2: Y(v), stroke: css(k ? "--grid" : "--axis")}, svg);
    tx(svg, l - 6, Y(v), fmtv(v), {"text-anchor": "end", "dominant-baseline": "central", "font-size": 10, style: "font-variant-numeric:tabular-nums"}); }
  tx(svg, l, 12, label, {"font-size": 11, "font-weight": 650, style: "fill:var(--ink)"});
  D.forEach((d, i) => { if (d.day.endsWith("-01")) tx(svg, Math.max(X(i), l + 12), H - 6, new Date(d.day + "T00:00:00").toLocaleDateString("en-GB", {month: "short"}), {"text-anchor": "middle", "font-size": 10}); });
  el("path", {d: D.map((d, i) => (i ? "L" : "M") + X(i) + "," + Y(d[key])).join(""), fill: "none", stroke: css("--s1"), "stroke-width": 2, "stroke-linejoin": "round"}, svg);
  let nEv = 0;
  D.forEach((d, i) => { if (!d.event) return;
    el("line", {x1: X(i), x2: X(i), y1: t, y2: H - b, stroke: css("--axis")}, svg);
    el("circle", {cx: X(i), cy: Y(d[key]), r: 4, fill: css("--s1"), stroke: css("--surface"), "stroke-width": 2}, svg);
    if (id === "dailySessions") { nEv += 1; tx(svg, X(i) + 4, t - 6 + (nEv % 2 === 0 ? 15 : 0), d.event, {"font-size": 10, style: "fill:var(--ink)"}); } });
  const cross = el("line", {y1: t, y2: H - b, stroke: css("--axis"), visibility: "hidden"}, svg);
  const hit = el("rect", {x: l, y: t, width: W - l - r, height: H - t - b, fill: "transparent"}, svg);
  hit.addEventListener("pointermove", e => { const rc = svg.getBoundingClientRect(), x = (e.clientX - rc.left) * W / rc.width;
    const i = Math.max(0, Math.min(D.length - 1, Math.round((x - l) / ((W - l - r) / (D.length - 1))))); const d = D[i];
    cross.setAttribute("x1", X(i)); cross.setAttribute("x2", X(i)); cross.setAttribute("visibility", "visible");
    show(e, [["s", d.day + (d.event ? " · " + d.event : "")], ["v", fmt(d.sessions) + " sessions"], ["s", pct(d.conversion, 2) + " converted · $" + fmt(Math.round(d.revenue_usd))]]); });
  hit.addEventListener("pointerleave", () => { cross.setAttribute("visibility", "hidden"); hide(); });
}

// whichever of white / near-black has more contrast on this fill (WCAG relative luminance)
function bestInk(hex) {
  const c = hex.replace("#", ""), ch = [0, 2, 4].map(i => parseInt(c.slice(i, i + 2), 16) / 255)
    .map(v => v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4));
  const L = 0.2126 * ch[0] + 0.7152 * ch[1] + 0.0722 * ch[2];
  return (1.05 / (L + 0.05)) >= ((L + 0.05) / (0.0033 + 0.05)) ? "#ffffff" : "#0b0b0b";
}
const BINS = [[0.005, "--q1", "under 0.5%"], [0.01, "--q2", "0.5–1%"], [0.02, "--q3", "1–2%"], [0.04, "--q4", "2–4%"], [0.08, "--q5", "4–8%"], [0.16, "--q6", "8–16%"], [1.01, "--q7", "16%+"]];
function cohorts() {
  const svg = document.getElementById("cohorts"); svg.replaceChildren();
  const C = R.cohorts; if (!C.length) return;
  const W = width("cohorts"), lw = 74, top = 20, rh = 24, n = C[0].retention.length, cw = (W - lw) / n, H = top + C.length * rh + 4;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  for (let k = 0; k < n; k++) tx(svg, lw + k * cw + cw / 2, 12, "W" + k, {"text-anchor": "middle", "font-size": 10});
  C.forEach((c, i) => { const y = top + i * rh;
    tx(svg, lw - 6, y + rh / 2, c.cohort.slice(5), {"text-anchor": "end", "dominant-baseline": "central", "font-size": 10.5, style: "fill:var(--ink)"});
    c.retention.forEach((v, k) => { if (v === null) return;
      const bin = k === 0 ? null : BINS.find(b => v < b[0]); const fill = k === 0 ? css("--neutral") : css(bin[1]);
      el("rect", {x: lw + k * cw + 1, y: y + 1, width: Math.max(1, cw - 2), height: rh - 2, rx: 3, fill}, svg);
      if (cw > 34) tx(svg, lw + k * cw + cw / 2, y + rh / 2, k === 0 ? "100%" : pct(v), {"text-anchor": "middle", "dominant-baseline": "central",
          "font-size": 9.5, style: "fill:" + bestInk(fill)});
      const hit = el("rect", {x: lw + k * cw, y, width: cw, height: rh, fill: "transparent"}, svg);
      hit.addEventListener("pointermove", e => show(e, [["v", pct(v, 2) + " came back"], ["s", "Week " + k + " after the week of " + c.cohort], ["s", fmt(c.users) + " new users in this cohort"]]));
      hit.addEventListener("pointerleave", hide); }); });
  const L = document.getElementById("cohortLegend"); L.replaceChildren(...BINS.map(([, v, s]) => { const sp = document.createElement("span"), i = document.createElement("i"); i.style.background = css(v); sp.append(i, document.createTextNode(s)); return sp; }));
}

function cats() {
  const svg = document.getElementById("cats"); svg.replaceChildren();
  const C = R.categories.filter(c => c.revenue_usd > 0), W = width("cats"), lw = Math.min(170, W * 0.42), rh = 26, H = C.length * rh + 6;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const max = Math.max(...C.map(c => c.revenue_usd), 1), X = v => (W - lw - 64) * v / max;
  C.forEach((c, i) => { const y = i * rh + 4, h = 18, bw = Math.max(2, X(c.revenue_usd));
    tx(svg, lw - 8, y + h / 2, c.category, {"text-anchor": "end", "dominant-baseline": "central", "font-size": 12, style: "fill:var(--ink)"});
    el("path", {d: `M${lw},${y} h${bw - 4} a4,4 0 0 1 4,4 v${h - 8} a4,4 0 0 1 -4,4 h${-(bw - 4)} z`, fill: css("--s1")}, svg);
    tx(svg, lw + bw + 6, y + h / 2, "$" + fmt(Math.round(c.revenue_usd)), {"dominant-baseline": "central", "font-size": 11, style: "font-variant-numeric:tabular-nums"});
    const hit = el("rect", {x: 0, y: y - 2, width: W, height: rh, fill: "transparent"}, svg);
    hit.addEventListener("pointermove", e => show(e, [["v", "$" + fmt(Math.round(c.revenue_usd))], ["s", c.category], ["s", fmt(c.units) + " units · " + fmt(c.views) + " product views"],
      ["s", c.cart_per_view === null ? "" : pct(c.cart_per_view) + " of views led to an add-to-cart"]])); hit.addEventListener("pointerleave", hide); });
}

function callouts() {
  const m = R.mobile_vs_desktop, el2 = document.getElementById("mobileCallout");
  el2.textContent = R.device_sentence || "";
  const q = R.quality, Q = document.getElementById("quality"); Q.replaceChildren();
  [`${pct(q.purchases_without_add_to_cart_share, 0)} of purchases happen in a session with no add-to-cart: the shopper built the cart on an earlier visit. A one-visit funnel can't see that, so its last steps look smaller than real buying.`,
   `Category names differ between "viewed" and "purchased" events in this sample, so view-to-cart rates are only shown where a category has real view counts.`,
   `${pct(q.unknown_channel_share)} of sessions have a channel Google obfuscated in this public sample.`,
   `Channel is the visitor's first-ever source, not the source of each visit.`,
   `Segment differences are observations, not experiments: test before acting on them.`].forEach(s => { const p = document.createElement("p"); p.style.margin = "0 0 6px"; p.textContent = "• " + s; Q.appendChild(p); });
}

function tables() {
  const T = document.getElementById("tables"); T.replaceChildren();
  const mk = (title, head, rows) => { const h = document.createElement("h3"); h.textContent = title; h.style.fontSize = "15px"; T.appendChild(h);
    const t = document.createElement("table"), tr = document.createElement("tr"); head.forEach(x => { const th = document.createElement("th"); th.textContent = x; tr.appendChild(th); }); t.appendChild(tr);
    rows.forEach(r => { const row = document.createElement("tr"); r.forEach(v => { const td = document.createElement("td"); td.textContent = v; row.appendChild(td); }); t.appendChild(row); }); T.appendChild(t); };
  mk("Funnel", ["Step", "Sessions", "From previous", "Lost"], R.funnel.map(s => [s.step, fmt(s.closed), pct(s.step_conversion), fmt(s.drop_off)]));
  const seg = r => [r.segment, fmt(r.sessions), pct(r.conversion, 2), pct(r.ci[0], 2) + " – " + pct(r.ci[1], 2), "$" + r.revenue_per_session.toFixed(2)];
  const sh = ["Segment", "Sessions", "Conversion", "95% CI", "Revenue/session"];
  mk("Device", sh, R.device.map(seg)); mk("Channel", sh, R.channel.map(seg)); mk("New vs returning", sh, R.new_vs_returning.map(seg)); mk("Countries", sh, R.country.map(seg));
  mk("Retention", ["Cohort", "Users", ...R.cohorts[0]?.retention.map((_, k) => "W" + k) || []], R.cohorts.map(c => [c.cohort, fmt(c.users), ...c.retention.map(v => v === null ? "" : pct(v))]));
  mk("Categories", ["Category", "Views", "Add-to-carts", "Units", "Revenue"], R.categories.map(c => [c.category, fmt(c.views), fmt(c.add_to_carts), fmt(c.units), "$" + fmt(Math.round(c.revenue_usd))]));
}

// ---------------------------------------------------------------- per visit vs per shopper
function vsChart() {
  const svg = document.getElementById("vsChart"); svg.replaceChildren();
  const c = R.journeys.session_vs_user.cart_to_purchase, W = width("vsChart"), H = 150, lw = 112, rh = 54;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const rows = [["Per visit (usual)", c.per_session, css("--muted")], ["Per shopper", c.per_user, css("--s1")]];
  const max = Math.max(c.per_user, c.per_session) * 1.25, X = v => (W - lw - 70) * v / max;
  rows.forEach(([lab, v, col], i) => { const y = 14 + i * rh, h = 30, bw = X(v);
    tx(svg, lw - 10, y + h / 2, lab, {"text-anchor": "end", "dominant-baseline": "central", "font-size": 13, style: "fill:var(--ink)"});
    el("path", {d: `M${lw},${y} h${bw - 4} a4,4 0 0 1 4,4 v${h - 8} a4,4 0 0 1 -4,4 h${-(bw - 4)} z`, fill: col}, svg);
    tx(svg, lw + bw + 8, y + h / 2, pct(v), {"dominant-baseline": "central", "font-size": 20, "font-weight": 700, style: "fill:var(--ink)"}); });
  tx(svg, lw, H - 4, "share of carts that end in a purchase", {"font-size": 10, style: "fill:var(--muted)"});
  document.getElementById("vsCallout").textContent =
    `${fmt(c.bought_later_visit)} of ${fmt(c.buying_users)} buyers (${pct(c.bought_later_visit / c.buying_users, 0)}) came back on a later visit to buy. ` +
    `A per-visit funnel counts every one of them as an abandoned cart, so it understates cart conversion by ${pct(c.understatement_relative, 0)}.`;
}

function visits() {
  const svg = document.getElementById("visits"); svg.replaceChildren();
  const D = R.journeys.visits_to_purchase.distribution, W = width("visits"), H = 170, b = 34, t = 22;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const bw = W / D.length, max = Math.max(...D.map(d => d.share));
  D.forEach((d, i) => { const h = (H - t - b) * d.share / max, x = i * bw;
    el("path", {d: `M${x + 6},${H - b} v${-(h - 4)} a4,4 0 0 1 4,-4 h${bw - 20} a4,4 0 0 1 4,4 v${h - 4} z`, fill: css("--s1")}, svg);
    tx(svg, x + bw / 2, H - b - h - 6, pct(d.share, 0), {"text-anchor": "middle", "font-size": 11, style: "fill:var(--ink)"});
    tx(svg, x + bw / 2, H - b + 14, d.label, {"text-anchor": "middle", "font-size": 11});
    const hit = el("rect", {x, y: t, width: bw, height: H - t - b, fill: "transparent"}, svg);
    hit.addEventListener("pointermove", e => show(e, [["v", fmt(d.buyers) + " buyers"], ["s", "first purchase on visit " + d.label]])); hit.addEventListener("pointerleave", hide); });
  el("line", {x1: 0, x2: W, y1: H - b, y2: H - b, stroke: css("--axis")}, svg);
  tx(svg, W / 2, H - 4, "visit number", {"text-anchor": "middle", "font-size": 10, style: "fill:var(--muted)"});
}

// ---------------------------------------------------------------- reminder timing
function hoursLabel(h) { return h < 24 ? h + " hours" : (h / 24) + (h === 24 ? " day" : " days"); }
function curve() {
  const svg = document.getElementById("curve"); svg.replaceChildren();
  const rc = R.journeys.return_curve, Hs = rc.hours, S = rc.share_of_eventual_returners;
  const k = +document.getElementById("remind").value, W = width("curve"), H = 200, l = 44, r = 14, t = 12, b = 30;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const X = i => l + i * (W - l - r) / (Hs.length - 1), Y = v => t + (1 - v) * (H - t - b);   // equal spacing per step
  [0, 0.25, 0.5, 0.75, 1].forEach(v => { el("line", {x1: l, x2: W - r, y1: Y(v), y2: Y(v), stroke: css(v ? "--grid" : "--axis")}, svg);
    tx(svg, l - 6, Y(v), pct(v, 0), {"text-anchor": "end", "dominant-baseline": "central", "font-size": 10}); });
  Hs.forEach((h, i) => { if (W > 520 || i % 2 === 0) tx(svg, X(i), H - 10, h < 24 ? h + "h" : (h / 24) + "d", {"text-anchor": "middle", "font-size": 10}); });
  el("path", {d: S.map((v, i) => (i ? "L" : "M") + X(i) + "," + Y(v)).join(" "), fill: "none", stroke: css("--s1"), "stroke-width": 2, "stroke-linejoin": "round"}, svg);
  el("line", {x1: X(k), x2: X(k), y1: t, y2: H - b, stroke: css("--s2"), "stroke-width": 2}, svg);
  el("circle", {cx: X(k), cy: Y(S[k]), r: 5, fill: css("--s2"), stroke: css("--surface"), "stroke-width": 2}, svg);
  const ly = Y(S[k]) - 10 < t + 12 ? Y(S[k]) + 18 : Y(S[k]) - 10;   // near the top: put the label below the point
  tx(svg, Math.min(X(k) + 8, W - 120), ly, pct(S[k], 0) + " already back", {"font-size": 11, "font-weight": 650, style: "fill:var(--ink)"});
  document.getElementById("remindLabel").textContent = hoursLabel(Hs[k]);
  document.getElementById("remindCallout").textContent =
    `At ${hoursLabel(Hs[k])}, ${pct(S[k], 0)} of the shoppers who will come back have already returned on their own, so a reminder then ` +
    `won't take credit for their purchases. The other ${pct(1 - S[k], 0)} of returners, and every shopper who would never come back ` +
    `(${pct(1 - rc.bought_by[rc.bought_by.length - 1], 0)} of all open carts), can still be reached.`;
}

// ---------------------------------------------------------------- experiment power (same formula as ga4/experiments.py)
const ZA = 1.959964, ZB = 0.841621;
function nPerArm(p1, p2) { const pb = (p1 + p2) / 2, a = ZA * Math.sqrt(2 * pb * (1 - pb)), b = ZB * Math.sqrt(p1 * (1 - p1) + p2 * (1 - p2)); return (a + b) ** 2 / (p2 - p1) ** 2; }
function mdeJS(p, n, up) { let lo = 1e-6, hi = up ? 1 - p - 1e-9 : p - 1e-9; if (nPerArm(p, up ? p + hi : p - hi) > n) return NaN;
  for (let i = 0; i < 100; i++) { const m = (lo + hi) / 2; if (nPerArm(p, up ? p + m : p - m) <= n) hi = m; else lo = m; } return hi; }
let testId = null;
function testChips() {
  const C = document.getElementById("testChips");
  R.experiments.forEach((e, i) => { const b = document.createElement("button"); b.className = "chip"; b.type = "button"; b.dataset.id = e.id;
    b.textContent = {bags: "Bags pages", sitewide: "All product pages", reminder: "Cart reminder", paid: "Paid search holdout"}[e.id] || e.id;
    b.addEventListener("click", () => { testId = e.id; C.querySelectorAll(".chip").forEach(c => c.setAttribute("aria-pressed", String(c.dataset.id === e.id))); power(); });
    C.appendChild(b); if (i === 0) testId = e.id; });
  C.querySelector(".chip").setAttribute("aria-pressed", "true");
}
function power() {
  const svg = document.getElementById("power"); svg.replaceChildren();
  const e = R.experiments.find(x => x.id === testId), wk = +document.getElementById("weeks").value, up = e.target_lift >= 0;
  const W = width("power"), H = 200, l = 50, r = 14, t = 12, b = 30;
  svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
  const pts = []; for (let w = 1; w <= 26; w++) pts.push([w, mdeJS(e.baseline, e.weekly_units * w / 2, up)]);
  const finite = pts.filter(p => p[1] === p[1]).map(p => p[1]), target = Math.abs(e.target_lift);
  const max = Math.max(target * 1.4, ...(finite.length ? [Math.min(Math.max(...finite), target * 6)] : [target * 2]));
  const X = w => l + (w - 1) * (W - l - r) / 25, Y = v => t + (1 - Math.min(v, max) / max) * (H - t - b);
  for (let k = 0; k <= 4; k++) { const v = max * k / 4; el("line", {x1: l, x2: W - r, y1: Y(v), y2: Y(v), stroke: css(k ? "--grid" : "--axis")}, svg);
    tx(svg, l - 6, Y(v), (100 * v).toFixed(1) + " pts", {"text-anchor": "end", "dominant-baseline": "central", "font-size": 10}); }
  [1, 4, 8, 13, 26].forEach(w => tx(svg, X(w), H - 10, w + "w", {"text-anchor": "middle", "font-size": 10}));
  el("line", {x1: l, x2: W - r, y1: Y(target), y2: Y(target), stroke: css("--s2"), "stroke-width": 2}, svg);
  tx(svg, W - r, Y(target) - 6, "the change we hope for: " + (100 * e.target_lift).toFixed(1) + " pts", {"text-anchor": "end", "font-size": 10.5, style: "fill:var(--ink)"});
  const line = pts.filter(p => p[1] === p[1]);
  if (line.length) el("path", {d: line.map((p, i) => (i ? "L" : "M") + X(p[0]) + "," + Y(p[1])).join(" "), fill: "none", stroke: css("--s1"), "stroke-width": 2}, svg);
  const cur = mdeJS(e.baseline, e.weekly_units * wk / 2, up);
  if (cur === cur) el("circle", {cx: X(wk), cy: Y(cur), r: 5, fill: css("--s1"), stroke: css("--surface"), "stroke-width": 2}, svg);
  document.getElementById("weeksLabel").textContent = wk + (wk === 1 ? " week" : " weeks");
  const ok = cur === cur && cur <= target;
  document.getElementById("powerCallout").textContent = `${e.name}: baseline ${pct(e.baseline, 2)}, about ${fmt(Math.round(e.weekly_units))} ${e.unit} a week. ` +
    (cur === cur ? `A ${wk}-week test can detect a change of ${(100 * cur).toFixed(1)} points or more. ` : `A ${wk}-week test can't detect any realistic change. `) +
    (ok ? `That covers the ${(100 * target).toFixed(1)}-point change we hope for, so the test is worth running.`
        : `The hoped-for ${(100 * target).toFixed(1)}-point change is smaller than that: it needs about ${e.weeks_for_target.toFixed(0)} weeks (${e.verdict}).`);
}

function render() { vsChart(); visits(); curve(); power(); funnel(); segChart("segDevice", R.device); segChart("segNew", R.new_vs_returning); segChart("segChannel", R.channel);
  segChart("segCountry", R.country); daily("dailySessions", "sessions", v => fmt(Math.round(v)), "Sessions per day");
  daily("dailyConv", "conversion", v => pct(v, 1), "Share of sessions that purchased"); cohorts(); cats(); }
head(); testChips(); callouts(); tables(); render();
document.getElementById("remind").addEventListener("input", curve);
document.getElementById("weeks").addEventListener("input", power);
let rt; addEventListener("resize", () => { clearTimeout(rt); rt = setTimeout(render, 120); });
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", render);
</script></body></html>
"""
