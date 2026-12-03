#!/usr/bin/env python3
"""Threaded OpenRouter per-shot defect battery for the-cozy-clover new-site sign-off."""
import base64, json, os, re, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

OUT = os.path.dirname(os.path.abspath(__file__))
KEY = None
for line in open(os.path.expanduser("~/.hermes/.env")):
    if line.startswith("OPENROUTER_API_KEY="):
        KEY = line.split("=", 1)[1].strip().strip('"').strip("'")
        break
assert KEY, "no OPENROUTER_API_KEY"

MODELS = ["google/gemini-3-flash-preview", "anthropic/claude-haiku-5.5"]

Q = ("This is a full-page {tag} ({w}px wide) screenshot of a coffee cafe website (dark espresso-brown theme, cream text, amber rules). "
     "List every visual or layout defect: misaligned columns/grids, text overflowing or clipped, "
     "uneven margins or spacing, overlapping elements, stretched or cropped images, broken nav or "
     "footer, inconsistent widths, garbled characters, anything visually off. Name the section and "
     "say exactly what is wrong. Do NOT flag: blank or gray map tiles inside the Google Maps embed "
     "box (known capture artifact), ordinary responsive "
     "line wrapping, 1-2px nits, dashed-border dash asymmetry, or pure black bands above/below content. "
     "If the page looks correct, say so. End your answer with exactly one line: VERDICT: CLEAN "
     "or VERDICT: MAP-BLANK (only if the only issue is the map box) or VERDICT: DEFECTS")

def call(model, path, tag, w):
    b64 = base64.b64encode(open(path, "rb").read()).decode()
    body = {
        "model": model,
        "max_tokens": 1400,
        "reasoning": {"effort": "low"},
        "messages": [{"role": "user", "content": [
            {"type": "text", "text": Q.format(tag=tag, w=w)},
            {"type": "image_url", "image_url": {"url": "data:image/png;base64," + b64}},
        ]}],
    }
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=90) as r:
            d = json.load(r)
    except Exception as e:
        return {"file": os.path.basename(path), "model": model, "error": str(e)[:200]}
    ch = (d.get("choices") or [{}])[0]
    content = ch.get("message", {}).get("content")
    if not content:
        return {"file": os.path.basename(path), "model": model, "error": "content=null finish=" + str(ch.get("finish_reason"))}
    m = re.findall(r"VERDICT:\s*(CLEAN|MAP-BLANK|DEFECTS)", content)
    return {"file": os.path.basename(path), "model": model,
            "verdict": m[-1] if m else "UNPARSED", "text": content.strip()[:700]}

def main():
    shots = sorted(f for f in os.listdir(OUT) if f.endswith(".png"))
    tasks = []
    for f in shots:
        tag = "mobile" if "_mobile" in f else "desktop"
        w = 390 if tag == "mobile" else 1280
        tasks.append((f, tag, w))
    results = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(call, MODELS[0], os.path.join(OUT, f), t, w): f for f, t, w in tasks}
        for fut in futs:
            pass
        # gather in order
        pairs = list(futs.items())
    # run first pass
    results = []
    with ThreadPoolExecutor(max_workers=5) as ex:
        outs = list(ex.map(lambda p: call(MODELS[0], os.path.join(OUT, p[0]), p[1], p[2]), tasks))
    results.extend(outs)
    # retry content=null/502-class with fallback model once
    retry = [t for t, r in zip(tasks, outs) if r.get("error")]
    if retry:
        with ThreadPoolExecutor(max_workers=5) as ex:
            outs2 = list(ex.map(lambda p: call(MODELS[1], os.path.join(OUT, p[0]), p[1], p[2]), retry))
        results.extend(outs2)
    json.dump(results, open(os.path.join(OUT, "vision-results.json"), "w"), indent=1)
    from collections import Counter
    c = Counter(r.get("verdict") or "ERR:" + str(r.get("error", ""))[:40] for r in results)
    print(json.dumps(c, indent=1))
    for r in results:
        if r.get("verdict") == "DEFECTS":
            print("DEFECTS ->", r["file"], "|", r["text"][:400].replace("\n", " "))
    for r in results:
        if r.get("error"):
            print("ERROR ->", r["file"], r["model"], r["error"][:120])

main()
