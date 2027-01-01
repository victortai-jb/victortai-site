"""Market rents page and three tools. build.py calls register(B) with its own module.
data/market.json holds aggregates only (area, sample size, quartiles). Never add posts, names or phone numbers to it."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
M = json.load(open(os.path.join(HERE, "data", "market.json"), encoding="utf-8"))
MON = ["", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
UPDATED, MIN_N = M["updated"], M["min_n"]
PATHS = {"market": "/market/johor-bahru-factory-shop-rent/", "worth": "/tools/rent-estimate/",
         "finder": "/tools/find-factory/", "movein": "/tools/factory-move-in-cost/"}
KINDS = [("ind", "Factories and warehouses", "built-up area"), ("gf", "Ground floor shops", "floor area"), ("uf", "Upper floor shops and offices", "floor area")]

def nice(d): y, m, x = d.split("-"); return f"{int(x)} {MON[int(m)]} {y}"
PERIOD = f'{nice(M["period"][0])} to {nice(M["period"][1])}'
def has(c): return c["n"] >= MIN_N
def rng(c): return f'RM{c["p25"]:.2f} to RM{c["p75"]:.2f}'
ALL = {k: M["cells"][k]["_all"] for k, *_ in KINDS}
TOTAL = sum(c["n"] for c in ALL.values())
ASKING = "These are asking rents from listings, not signed rents. The rent finally agreed is often different."

def faq_html(qs):
    return '<section><h2>Questions.</h2><div class="faq">' + "".join(f"<article><h3>{q}</h3><p>{a}</p></article>" for q, a in qs) + "</div></section>"
def faq_ld(qs):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qs]}

def best(kind):
    rows = [(a, c) for a, c in M["cells"][kind].items() if a != "_all" and has(c)]
    return max(rows, key=lambda r: r[1]["median"]), min(rows, key=lambda r: r[1]["median"])

(GH, GHC), (GL, GLC) = best("gf")
MARKET_FAQ = [
    ("How much is factory rent per sqft in Johor Bahru?",
     f'Half of the {ALL["ind"]["n"]} factory and warehouse listings we counted ask between {rng(ALL["ind"])} per sqft of built-up a month. The middle asking rent is RM{ALL["ind"]["median"]:.2f}. Period: {PERIOD}.'),
    ("How much is shop rent per sqft in Johor Bahru?",
     f'Ground floor shops mostly ask {rng(ALL["gf"])} per sqft a month, and upper floors {rng(ALL["uf"])}. Location moves the number a lot: the middle asking rent for a ground floor is RM{GHC["median"]:.2f} in {GH} and RM{GLC["median"]:.2f} in {GL}.'),
    ("Are these the rents tenants really pay?", "No. They are asking rents from listings. Signed rents are not public, and the final rent depends on negotiation, condition, power supply and lease length."),
    ("Why do some areas show no number?", f"An area needs at least {MIN_N} different units before we show a range. Below that, one unusual unit can swing the result."),
]
WORTH_FAQ = [
    ("How do I work out the rent of my factory?", "Multiply the built-up area in sqft by the asking rent per sqft in your area. A 5,000 sqft factory at RM2.00 per sqft is RM10,000 a month."),
    ("Why is a ground floor shop priced differently from the upper floors?", f'Customers walk into the ground floor, so it rents for more. In our count the middle asking rent is RM{ALL["gf"]["median"]:.2f} per sqft for ground floors and RM{ALL["uf"]["median"]:.2f} for upper floors.'),
    ("Is this a valuation?", "No. It is a quick estimate from asking rents. It does not see your unit's condition, frontage, power supply, height or lorry access."),
]
FINDER_FAQ = [
    ("What do I need to know before looking for a factory?", "Five things: built-up area, power supply in amps, clear height, monthly budget, and the industrial category your activity needs."),
    ("What if none of the units fit?", "Send the requirement on WhatsApp. The tool only searches the units on this website, and Victor can look further."),
    ("Why does height say “to confirm”?", "The listing does not state it. Victor will confirm it with the owner before you view."),
]
MOVEIN_FAQ = [
    ("What do I pay before moving into a rented factory in Johor Bahru?", "Usually the first month's rent in advance, a security deposit, sometimes a utility deposit, and stamping for the tenancy agreement. Renovation and machine set-up come on top."),
    ("How many months of deposit is normal?", "This calculator starts with a two-month security deposit. The landlord sets the actual terms, so change the number to match your offer."),
    ("How is the stamping fee estimated?", "Take the yearly rent, divide by 250 and round up. Multiply by RM1 for a tenancy of up to 1 year, RM3 for over 1 to 3 years, RM5 for over 3 to 5 years, or RM7 for over 5 years. Add RM10 for the duplicate copy. Example: RM6,000 a month for 2 years is RM864, plus RM10. This is an estimate. The Inland Revenue Board (LHDN) decides the actual duty."),
]

def register(B):
    C, wa, html_cta = B.CONFIG, B.wa, B.cta
    by = lambda: f'<p class="byline">By Victor Tai (Tai Sing Thong), {C["ren"]}, The Roof Realty · Updated {nice(UPDATED)}</p>'
    opts = lambda xs: "".join(f'<option value="{v}">{t}</option>' for v, t in xs)
    data = lambda i, o: f'<script type="application/json" id="{i}">{json.dumps(o, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>'
    def row(i, label, val="", pre="", suf="", hint=""):
        return (f'<div class="row"><label for="{i}">{label}</label><div class="field">{f"<span>{pre}</span>" if pre else ""}'
                f'<input id="{i}" inputmode="decimal" value="{val}">{f"<span>{suf}</span>" if suf else ""}</div></div>' + (f'<p class="hint">{hint}</p>' if hint else ""))
    def sel(i, label, xs): return f'<div class="row wide"><label for="{i}">{label}</label><select id="{i}">{opts(xs)}</select></div>'
    def hero(eye, h1, lead, extra=""):
        return f'<section class="hero solo"><div><p class="eyebrow">{eye}</p><h1 class="h1m">{h1}</h1><p class="lead">{lead}</p>{extra}{by()}</div></section>'

    def table(kind, label, basis):
        body = ""
        for a, c in M["cells"][kind].items():
            if a == "_all": continue
            body += (f'<tr><td>{a}</td><td class="n">RM{c["p25"]:.2f} to {c["p75"]:.2f}</td><td class="n">RM{c["median"]:.2f}</td><td class="n">{c["n"]}</td></tr>' if has(c)
                     else f'<tr class="nd"><td>{a}</td><td colspan="2">Not enough data</td><td class="n">{c["n"]}</td></tr>')
        t = ALL[kind]
        body += f'<tr class="total"><td>All areas</td><td class="n">RM{t["p25"]:.2f} to {t["p75"]:.2f}</td><td class="n">RM{t["median"]:.2f}</td><td class="n">{t["n"]}</td></tr>'
        return (f'<section id="{kind}"><h2>{label}.</h2><p class="lead center2">Asking rent per sqft of {basis}, per month.</p>'
                f'<div class="panel rents"><table><thead><tr><th>Area</th><th>Typical range</th><th>Middle</th><th>Units</th></tr></thead><tbody>{body}</tbody></table></div></section>')

    def market(c):
        size = "".join(f'<tr><td>{s["band"]}</td><td class="n">RM{s["p25"]:.2f} to {s["p75"]:.2f}</td><td class="n">RM{s["median"]:.2f}</td><td class="n">{s["n"]}</td></tr>' if has(s)
                       else f'<tr class="nd"><td>{s["band"]}</td><td colspan="2">Not enough data</td><td class="n">{s["n"]}</td></tr>' for s in M["factory_size"])
        lim = M["limits"]
        stats = "".join(f'<div class="stat"><b>RM{ALL[k]["median"]:.2f}</b><span>{l}</span><small>{rng(ALL[k])} typical</small></div>' for k, l, _ in KINDS)
        return hero("Market rents", "Factory and shop rents in Johor Bahru",
                    f'Factories in Johor Bahru are asking {rng(ALL["ind"])} per sqft a month. Ground floor shops ask {rng(ALL["gf"])}, and upper floors {rng(ALL["uf"])}.',
                    f'<p class="trust">{TOTAL} different units · {PERIOD} · Asking rents, not signed rents</p>') + f'''
<section><div class="stats three">{stats}</div><p class="note center2">Middle asking rent per sqft, per month.</p></section>
{"".join(table(*k) for k in KINDS)}
<section><h2>Factory rent by size.</h2><p class="lead center2">All areas together, per sqft of built-up, per month.</p>
  <div class="panel rents"><table><thead><tr><th>Built-up</th><th>Typical range</th><th>Middle</th><th>Units</th></tr></thead><tbody>{size}</tbody></table></div></section>
<section><h2>How we count.</h2>
  <p><strong>In one line:</strong> we take rental listings that state both a rent and a size, count each unit once, and divide the monthly rent by the sqft.</p>
  <ul class="steps">
    <li><strong>Source.</strong> Property agents' rental listings for the Johor Bahru area, {PERIOD}.</li>
    <li><strong>Asking rent.</strong> {ASKING}</li>
    <li><strong>Typical range.</strong> The middle half of the listings. A quarter ask less and a quarter ask more. “Middle” is the median.</li>
    <li><strong>Repeats.</strong> Listings with the same area, size and rent count as one unit.</li>
    <li><strong>Size.</strong> Factories use the stated built-up area. Shops use the area of one floor: the lot width times depth, or the stated floor area when it is given.</li>
    <li><strong>Left out.</strong> Rents that are clearly out of line: factories outside RM{lim["ind"][0]:.2f} to RM{lim["ind"][1]:.2f} per sqft, ground floors outside RM{lim["gf"][0]:.2f} to RM{lim["gf"][1]:.2f}, upper floors outside RM{lim["uf"][0]:.2f} to RM{lim["uf"][1]:.2f}. Whole-block rents and listings where the floor is unclear are also left out.</li>
    <li><strong>Small samples.</strong> Under {MIN_N} units, we write “Not enough data”.</li>
  </ul></section>
<section><h2>What is your unit worth?</h2><p class="center2">Use the same numbers on your own factory or shop.</p>
  <p class="cta"><a class="btn" href="{c.url("worth")}">Estimate my rent</a><a class="textlink" href="{wa("Hi Victor, I saw the rent figures on your website. I have a unit to rent out at: ")}">Ask Victor about my unit ›</a></p></section>
''' + faq_html(MARKET_FAQ)

    def worth(c):
        areas = [(a, a) for a in M["cells"]["ind"] if a != "_all"]
        return hero("Tool for owners", "What is my factory or shop worth in rent?",
                    f"Pick the area, type in the size, and see what similar units are asking today. Based on {TOTAL} rental listings.") + f'''
<section class="calc">
  <form class="panel" id="worth-form" autocomplete="off">
    {sel("worth-kind", "Property type", [("ind", "Factory or warehouse"), ("gf", "Shop, ground floor"), ("uf", "Shop or office, upper floor")])}
    {sel("worth-area", "Area", areas)}
    {row("worth-size", '<span id="worth-sizelab">Built-up area</span>', "5,000", "", "sqft")}
    <p class="hint" id="worth-hint"></p>
  </form>
  <div class="results" aria-live="polite">
    <div class="verdict plain"><p id="worth-lab"></p><div class="big" id="worth-out"></div><p id="worth-sub"></p></div>
    <p class="note" id="worth-note"></p>
    <a class="btn block" id="worth-wa" href="{wa("Hi Victor, I used the rent estimate on your website.")}">Ask Victor to check my unit</a>
  </div>
  {data("market-data", dict(min=MIN_N, cells=M["cells"]))}
</section>
<section><h2>What moves the rent.</h2><ul class="steps">
  <li><strong>Factories:</strong> power supply, clear height, floor loading, and whether a container lorry can turn in.</li>
  <li><strong>Shops:</strong> main road or inner road, corner or intermediate lot, parking, and the shops beside you.</li>
  <li><strong>Both:</strong> condition, lease length, and how long you can afford to wait.</li></ul>
  <p>{ASKING} Listings counted: {PERIOD}. <a href="{c.url("market")}">See every area and how we count ›</a></p>
  <p>Have an offer already? <a href="{c.url("tool")}">Check whether to accept it or wait ›</a></p></section>
''' + faq_html(WORTH_FAQ)

    def finder(c):
        us = [dict(t=f'{u["category"]}, {u["estate"]}', a=u["area"], url=c.url("u:" + u["slug"]), rent=u.get("rent"), sale=u.get("sale"), sqft=u.get("builtup_sqft"),
                   amp=int("".join(x for x in (u.get("power") or "") if x.isdigit()) or 0) or None, ht=u.get("height_ft"), price=u["price_text"]) for u in B.UNITS if u["kind"] == "ind"]
        return hero("Tool for business owners", "Find a factory in Johor Bahru",
                    "Tell us the size, power, height and budget. See which units fit, and send the whole requirement to Victor in one tap.") + f'''
<section class="calc">
  <form class="panel" id="find-form" autocomplete="off">
    {sel("find-deal", "Rent or buy", [("rent", "Rent"), ("sale", "Buy")])}
    {row("find-size", "Built-up needed", "5,000", "", "sqft")}
    {row("find-amp", "Power needed", "", "", "amp")}
    {row("find-ht", "Clear height needed", "", "", "ft")}
    {row("find-budget", '<span id="find-budlab">Budget a month</span>', "", "RM", "")}
    <p class="hint">Leave a box empty if it does not matter.</p>
  </form>
  <div class="results" aria-live="polite">
    <div class="verdict plain"><div class="big" id="find-head"></div><p id="find-sub"></p></div>
    <div id="find-list" class="flist"></div>
    <a class="btn block" id="find-wa" href="{wa("Hi Victor, I found you through your website. I am looking for a factory.")}">Send this to Victor on WhatsApp</a>
  </div>
  {data("find-data", dict(units=us, size=M["factory_size"], min=MIN_N))}
</section>
<section><h2>Check these before you sign.</h2><ul class="steps">
  <li><strong>Power.</strong> Add up the load of your machines first. An upgrade costs money and weeks.</li>
  <li><strong>Height.</strong> It decides your racking levels and whether a crane fits.</li>
  <li><strong>Industrial category.</strong> Light or medium must match your activity. Confirm with the local council.</li></ul>
  <p><a href="{c.url("movein")}">Work out the move-in cost ›</a></p></section>
''' + faq_html(FINDER_FAQ)

    def movein(c):
        return hero("Tool for tenants", "How much cash do I need to rent a factory?",
                    "Rent is only the start. Add the deposits and stamping, and see the full amount to prepare before you get the keys.") + f'''
<section class="calc">
  <form class="panel" id="move-form" autocomplete="off">
    {row("move-rent", "Monthly rent", "10,000", "RM")}
    {sel("move-years", "Tenancy", [("1", "1 year"), ("2", "2 years"), ("3", "3 years"), ("4", "4 years"), ("5", "5 years"), ("6", "Over 5 years")])}
    <div class="grp">Terms from your landlord</div>
    {row("move-adv", "Advance rent", "1", "", "mth")}
    {row("move-sec", "Security deposit", "2", "", "mth")}
    {row("move-util", "Utility deposit", "0", "", "mth", "Some landlords ask for half a month or one month. Type in what yours asks.")}
    {row("move-fee", "Agent fee you pay", "0", "", "mth", "Depends on the deal. If you pay one, 8% service tax is added.")}
  </form>
  <div class="results" aria-live="polite">
    <div class="verdict plain"><p>Estimated cash before moving in</p><div class="big" id="move-total"></div><p id="move-sub"></p></div>
    <div class="panel" id="move-lines"></div>
    <p class="note" id="move-stampnote"></p>
    <a class="btn block" id="move-wa" href="{wa("Hi Victor, I used the move-in cost calculator on your website.")}">Ask Victor to check this</a>
  </div>
</section>
<section><h2>What is not included.</h2><ul class="steps">
  <li>Renovation, racking and machine installation.</li>
  <li>Power upgrade and new utility accounts.</li>
  <li>Legal fees for the tenancy agreement, if a lawyer prepares it.</li>
  <li>Service tax on rent, if your landlord charges it.</li></ul>
  <p>All figures are estimates. The stamping fee is RM1, RM3, RM5 or RM7 for every RM250 of yearly rent, for tenancies of up to 1, 3, 5 or more than 5 years, plus RM10 for the duplicate copy. Source: LHDN, <a href="https://www.hasil.gov.my/wp-content/uploads/Stamp-Act-Act-378-online-version-as-at-1-January-2026.pdf" rel="noopener">Stamp Act 1949, First Schedule, item 49(a)</a>.</p>
  <p><a href="{c.url("finder")}">Find a factory ›</a></p></section>
''' + faq_html(MOVEIN_FAQ)

    meta = {"market": (f"Johor Bahru Factory & Shop Rent per Sqft ({MON[int(UPDATED[5:7])]} {UPDATED[:4]}) | Victor Tai",
                       f'Asking rent per sqft in Johor Bahru by area: factories {rng(ALL["ind"])}, ground floor shops {rng(ALL["gf"])}, upper floors {rng(ALL["uf"])}. From {TOTAL} units.'),
            "worth": ("What Is My Factory or Shop Worth in Rent? Johor Bahru | Victor Tai", "Free rent estimate for factory and shop owners in Johor Bahru. Pick the area and size to see what similar units are asking per month."),
            "finder": ("Find a Factory in Johor Bahru by Size, Power and Budget | Victor Tai", "Enter the built-up, power supply, clear height and budget you need. See matching factories in Johor Bahru and send the requirement to Victor Tai on WhatsApp."),
            "movein": ("Factory Rental Move-in Cost Calculator, Malaysia | Victor Tai", "Work out the cash you need before renting a factory: advance rent, security deposit, utility deposit and an estimate of the stamping fee.")}
    author = {"@id": C["domain"] + "/#victor-tai", "@type": "Person", "name": "Victor Tai"}
    for k, fn, fq in (("market", market, MARKET_FAQ), ("worth", worth, WORTH_FAQ), ("finder", finder, FINDER_FAQ), ("movein", movein, MOVEIN_FAQ)):
        B.PAGES.append(k); B.PATHS[k] = PATHS[k]; B.BUILDERS[k] = fn; B.META[("en", k)] = meta[k]; B.LASTMOD[k] = UPDATED
        url = C["domain"] + PATHS[k]; name = meta[k][0].split(" | ")[0]
        main = ({"@context": "https://schema.org", "@type": "Dataset", "name": name, "description": meta[k][1] + " " + ASKING, "url": url, "creator": author,
                 "temporalCoverage": "/".join(M["period"]), "spatialCoverage": {"@type": "Place", "name": "Johor Bahru, Johor, Malaysia"}, "dateModified": UPDATED,
                 "inLanguage": "en", "isAccessibleForFree": True, "measurementTechnique": "Median and middle half (25th to 75th percentile) of asking rents, each unit counted once",
                 "variableMeasured": [{"@type": "PropertyValue", "name": f"{l}, asking rent per sqft per month", "unitText": "MYR per sqft per month", "minValue": ALL[q]["p25"], "maxValue": ALL[q]["p75"], "value": ALL[q]["median"]} for q, l, _ in KINDS]}
                if k == "market" else
                {"@context": "https://schema.org", "@type": "WebApplication", "name": name, "description": meta[k][1], "url": url, "applicationCategory": "BusinessApplication", "operatingSystem": "Any",
                 "offers": {"@type": "Offer", "price": "0", "priceCurrency": "MYR"}, "author": author, "dateModified": UPDATED})
        B.EXTRA_LD[k] = [main, faq_ld(fq)]

def tiles(c):
    rows = [("market", "Market rents", "Factory and shop rents by area", "What owners are asking per sqft, area by area.", "See rents"),
            ("worth", "For owners", "What is my unit worth in rent?", "Area and size in, asking range out.", "Estimate my rent"),
            ("finder", "For business owners", "Find a factory", "Search by size, power, height and budget.", "Start searching"),
            ("movein", "For tenants", "Factory move-in cost", "Deposits and stamping, added up before you sign.", "Work it out")]
    return '<section id="tools"><h2>Know the numbers first.</h2><div class="areas four">' + "".join(
        f'<a class="area" href="{c.url(k)}"><span class="eyebrow">{e}</span><h3>{t}</h3><p>{d}</p><span class="go">{g} ›</span></a>' for k, e, t, d, g in rows) + "</div></section>"
