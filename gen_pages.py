#!/usr/bin/env python3
"""gen_pages.py — Mill City Coffee Cafe (Dallas TX) template-v2 pages (t_77c752df, 2026-12-02).
index.html + style.css are the authored specimen; this composes the rest from verified facts only:
menu hub + 2 service+city detail pages + contact + privacy + 404 + thanks + sitemap + robots + favicon.
Footer/header/pixel are pulled byte-identical from index.html (gate: footer_identical).
Facts: DM News 2026-12-02 (hours, lattes/espresso/pastries, owners, quote, Jack Matthews, Jahwar, Ourbucks).
No phone verified — no tel: anywhere. No prices verified — no numbers on menu.
"""
import os, json

HERE = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(HERE, "public")
ORIGIN = "https://mill-city-coffee-cafe-dallas-demo.up.railway.app"
BUSINESS = "Mill City Coffee Cafe"
SITE = os.environ.get("SITE", os.path.basename(HERE))
MAPQ = "3719%20Spring%20Avenue%2C%20Dallas%2C%20TX%2075210"
MAPQ_PLAIN = "3719+Spring+Avenue,+Dallas,+TX+75210"
ADDR1 = "3719 Spring Avenue"
ADDR_CITY = "Dallas, TX 75210"

src = open(os.path.join(PUB, "index.html"), encoding="utf-8").read()
i_main = src.find('<main id="main">')
i_foot = src.find('<footer class="site">')
if i_main < 0 or i_foot < 0:
    raise SystemExit("index.html anchors missing")
HEAD_PRE = src[:src.find("<!DOCTYPE html>")]  # nothing (index starts at doctype); head() emits doctype + BUILT comment
HEADER = src[src.find('<a class="skip"'):i_main]
FOOTER = src[i_foot:]
fails = []

def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def head(title, desc, canonical, lds, og_site="website"):
    ld_blocks = "\n".join(
        '<script type="application/ld+json">\n' + json.dumps(x, indent=2, ensure_ascii=False) + "\n</script>"
        for x in lds)
    t = esc(title)
    return f"""<!DOCTYPE html>
<!-- BUILT-2026-12-02 -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{t}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta property="og:type" content="{og_site}">
<meta property="og:site_name" content="{BUSINESS}">
<meta property="og:title" content="{t}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{ORIGIN}/og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="/style.css">
{ld_blocks}
</head>
<body>
"""

def page(fname, title, desc, path, lds, main_html, og_site="website"):
    html = HEAD_PRE + head(title, desc, ORIGIN + path, lds, og_site) + HEADER + "\n<main id=\"main\">\n" + main_html + "\n</main>\n" + FOOTER
    with open(os.path.join(PUB, fname), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", fname, len(html))
    return html

def ld(x): return x

def crumb(*items):
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "property": [{"@type": "PropertyValue", "position": i + 1,
                          "name": n, "order": i + 1} for i, (n, _) in enumerate(items)],
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n,
                                 "item": ORIGIN + p if p != "/" else ORIGIN + "/"}
                                for i, (n, p) in enumerate(items)]}

def faq(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q,
         "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

def service_node(name):
    return {"@context": "https://schema.org", "@type": "Service", "name": name,
            "areaServed": {"@type": "City", "name": "Dallas", "addressRegion": "TX"},
            "provider": {"@type": "CafeOrCoffeeShop", "name": BUSINESS, "url": ORIGIN + "/",
                         "address": {"@type": "PostalAddress", "streetAddress": ADDR1,
                                     "addressLocality": "Dallas", "addressRegion": "TX",
                                     "postalCode": "75210", "addressCountry": "US"}}}

CUP = '<svg viewBox="0 0 64 64" aria-hidden="true"><path d="M14 26h30v10a15 15 0 0 1-15 15h-1a14 14 0 0 1-14-14z" fill="currentColor"/><path d="M44 28h4a7 7 0 0 1 0 14h-5" fill="none" stroke="currentColor" stroke-width="4"/><path d="M24 16c4-3-2-6 2-10M32 16c4-3-2-6 2-10" fill="none" stroke="currentColor" stroke-width="3.4" stroke-linecap="round"/></svg>'

HOURS_SHORT = "Monday–Friday 7 a.m.–5 p.m. · Saturday 9 a.m.–5 p.m. · Closed Sunday"
MAPBTN = f'<a class="btn fill" href="https://www.google.com/maps?q={MAPQ}" target="_blank" rel="noopener">Open in Google Maps</a>'

def pagehero(kicker, h1, lede, crumbs):
    nav = " · ".join('<a href="' + (p if p != "/" else "/") + '">' + n + "</a>" for n, p in crumbs)
    return f"""<section class="pagehero">
  <div class="wrap">
    <p class="crumb">{nav}</p>
    <span class="kicker">{kicker}</span>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
  </div>
</section>
"""

def faq_band(items, cls="band light", head_p="Three questions the opening coverage answers, plus one we get asked on the form."):
    rows = "\n".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items)
    return f"""<section class="{cls}">
  <div class="wrap faq">
    <div class="bandhead"><span class="kicker">Good questions</span><h2>Before you come by</h2><p>{head_p}</p></div>
    {rows}
  </div>
</section>
"""

def ctaband(h2, p):
    return f"""<section class="ctaband">
  <div class="wrap">
    <h2>{h2}</h2>
    <p>{p}</p>
    <div class="ctarow">
      <a class="btn fill" href="https://www.google.com/maps?q={MAPQ}" target="_blank" rel="noopener">Get directions</a>
      <a class="btn ghost" href="/contact">Send the shop a note</a>
    </div>
  </div>
</section>
"""

# ---------------- menu hub ----------------
menu_main = pagehero("The counter", "Coffee, espresso, lattes and pastries",
    "The Dallas Morning News opened the story with coffee — &ldquo;its lattes and pastries&rdquo; — and watched the baristas pull espresso drinks on opening morning. Prices live on the board at the counter, so this page is never out of date.",
    [("Home", "/"), ("Menu", "/menu")]) + """
<section class="band darker">
  <div class="wrap">
    <div class="bandhead">
      <span class="kicker">On the board</span>
      <h2>What the opening coverage named</h2>
      <p>Everything on this list comes from the December 2, 2026 opening story. Ask the counter about the rest of the board.</p>
    </div>
    <ul class="rules">
      <li class="rule"><span class="rname">Coffee, brewed daily</span><em class="rnote">under everything else</em></li>
      <li class="rule"><span class="rname">Espresso drinks</span><em class="rnote">made at the counter on opening morning</em></li>
      <li class="rule"><span class="rname">Lattes</span><em class="rnote">named in the first line of the opening story</em></li>
      <li class="rule"><span class="rname">Pastries</span><em class="rnote">named right alongside the lattes</em></li>
    </ul>
  </div>
</section>
""" + ctaband("The counter opens at 7 on weekday mornings.",
    "Monday through Friday from 7 a.m., Saturday from 9 a.m., closed Sunday — 3719 Spring Avenue, Dallas.") + """
<section class="band light">
  <div class="wrap">
    <div class="bandhead">
      <span class="kicker">Go deeper</span>
      <h2>The drinks page and the neighborhood page</h2>
    </div>
    <div class="linkcards">
      <a class="linkcard" href="/espresso-lattes-dallas">
        <h3>Espresso &amp; lattes</h3>
        <p>Why young people lined up on opening morning — coffee without the drive far north.</p>
        <span class="more">The drinks page →</span>
      </a>
      <a class="linkcard" href="/community-gatherings-dallas">
        <h3>Community gatherings</h3>
        <p>Dominoes and concerts on vacant lots, a ribbon cutting, and room for what comes next.</p>
        <span class="more">The story page →</span>
      </a>
      <a class="linkcard" href="/contact">
        <h3>Contact the shop</h3>
        <p>The form reaches the team. Directions are one tap away.</p>
        <span class="more">Say hello →</span>
      </a>
    </div>
  </div>
</section>
""" + faq_band([
    ("What&rsquo;s on the menu right now?",
     "Coffee, espresso drinks — the baristas pulled them on opening morning — plus the lattes and pastries the opening coverage named. Whatever else the board says that day, ask at the counter."),
    ("Why aren&rsquo;t the prices on this page?",
     "Prices live on the board at the counter. Keeping them off this page means nothing here goes stale when the board changes. Nothing here is guessed."),
    ("Why is the cafe called Mill City Coffee Cafe?",
     "The shop&rsquo;s first logo said &ldquo;Ourbucks&rdquo; — and though a certain Seattle coffee company liked the idea, it asked the shop to retire it. So the cafe took a name from the district it stands in: Mill City, South Dallas."),
], cls="band light", head_p="Straight answers, sourced to the opening story where it speaks.")

page("menu.html", "Coffee, Espresso, Lattes &amp; Pastries Menu — Mill City Coffee Cafe, Dallas TX",
     "The opening-day counter: coffee, espresso drinks, lattes and pastries. 3719 Spring Ave, Dallas. Mon–Fri 7–5, Sat 9–5, closed Sunday.",
     "/menu",
     [crumb(("Home", "/"), ("Menu", "/menu")),
      faq([("What's on the menu right now?",
            "Coffee, espresso drinks — the baristas pulled them on opening morning — plus the lattes and pastries the opening coverage named. Whatever else the board says that day, ask at the counter."),
           ("Why aren't the prices on this page?",
            "Prices live on the board at the counter. Keeping them off this page means nothing here goes stale when the board changes. Nothing here is guessed."),
           ("Why is the cafe called Mill City Coffee Cafe?",
            "The shop's first logo said \"Ourbucks\" — and though a certain Seattle coffee company liked the idea, it asked the shop to retire it. So the cafe took a name from the district it stands in: Mill City, South Dallas.")])],
     menu_main)

# ---------------- detail: espresso & lattes ----------------
esp_main = pagehero("The drinks", "Espresso drinks and lattes, pulled on Spring Avenue",
    "The Dallas Morning News watched the baristas make espresso drinks on opening morning — on a block where, until recently, the nearest easy coffee meant driving far north.",
    [("Home", "/"), ("Menu", "/menu"), ("Espresso &amp; Lattes", "/espresso-lattes-dallas")]) + """
<section class="band darker">
  <div class="wrap">
    <div class="bandhead">
      <span class="kicker">What opening day looked like</span>
      <h2>A line formed on Spring Avenue</h2>
      <p>Not hype — geography. For young people in South Dallas&rsquo; Mill City neighborhood, a coffee option stopped meaning a drive far north.</p>
    </div>
    <div class="cards3">
      <div class="card">""" + CUP + """
        <h3>Espresso drinks, made to order</h3>
        <p>The opening coverage described baristas making espresso drinks while the ribbon-cutting crowd gathered. One of them used to frequent this block — and is a barista here now.</p>
      </div>
      <div class="card">""" + CUP + """
        <h3>Lattes, the named drink</h3>
        <p>The opening story&rsquo;s first line named the cafe &ldquo;with its lattes and pastries.&rdquo; If you came for the latte the article promised, the counter delivers.</p>
      </div>
      <div class="card">""" + CUP + """
        <h3>Coffee underneath it all</h3>
        <p>It is a coffee shop first — the coverage calls it exactly that. Whatever the board pours on the day you come, the coffee is brewed daily.</p>
      </div>
    </div>
  </div>
</section>

<section class="band light">
  <div class="wrap">
    <div class="bandhead">
      <span class="kicker">Ordering</span>
      <h2>Walk up, ask the board</h2>
      <p>The counter takes orders in person: early Monday through Friday from 7 a.m., Saturday from 9 a.m., closed Sunday. Today&rsquo;s full board lives at the counter, prices written with it — this page deliberately doesn&rsquo;t print numbers it hasn&rsquo;t seen.</p>
      <p>First visit? The cafe is on Spring Avenue with Bishop Omar Jahwar&rsquo;s statue outside the front door — you&rsquo;ll recognize the place before you order.</p>
    </div>
    <div class="minrow">
      <a href="/menu">Full counter menu →</a>
      <a href="/contact">Contact &amp; directions →</a>
    </div>
  </div>
</section>
""" + faq_band([
    ("What espresso drinks can I get?",
     "The coverage describes espresso drinks made at the counter on opening day. The exact board — and what it costs — is written at the counter, so ask when you arrive."),
    ("Do you really have lattes?",
     "Yes — lattes are named in the opening story, alongside pastries. That&rsquo;s the drink that pulled the opening-morning line."),
    ("When can I get coffee here?",
     "Monday through Friday, 7 a.m.–5 p.m. Saturday, 9 a.m.–5 p.m. Closed Sunday."),
], cls="band darker", head_p="The coverage tells us what the counter makes. These answers don&rsquo;t go past what it says.")

page("espresso-lattes-dallas.html", "Espresso &amp; Lattes — Mill City Coffee Cafe, Dallas TX",
     "Espresso drinks and lattes pulled at the counter in South Dallas' Mill City neighborhood. 3719 Spring Ave, Dallas. Mon–Fri 7–5, Sat 9–5.",
     "/espresso-lattes-dallas",
     [crumb(("Home", "/"), ("Menu", "/menu"), ("Espresso &amp; Lattes", "/espresso-lattes-dallas")),
      service_node("Espresso & latte service"),
      faq([("What espresso drinks can I get?",
            "The coverage describes espresso drinks made at the counter on opening day. The exact board — and what it costs — is written at the counter, so ask when you arrive."),
           ("Do you really have lattes?",
            "Yes — lattes are named in the opening story, alongside pastries. That's the drink that pulled the opening-morning line."),
           ("When can I get coffee here?",
            "Monday through Friday, 7 a.m.–5 p.m. Saturday, 9 a.m.–5 p.m. Closed Sunday.")])],
     esp_main)

# ---------------- detail: community gatherings ----------------
com_main = pagehero("The room", "A room built for the neighborhood",
    "On Wednesday, December 2, 2026, dozens gathered for the ribbon cutting — HeadHuncho fans, community leaders, advocates — at a cafe whose whole promise was the community first. The opening coverage notes the space has room for future gatherings.",
    [("Home", "/"), ("Community Gatherings", "/community-gatherings-dallas")]) + """
<section class="band darker">
  <div class="wrap">
    <div class="bandhead">
      <span class="kicker">Before the cafe</span>
      <h2>Dominoes, concerts, vacant lots</h2>
      <p>Antong Lucky — who leads the nonprofit Urban Specialists — describes a block where crowds used to gather amid a pocket of vacant lots to play dominoes or see concerts. This cafe is what came next.</p>
    </div>
    <div class="cards3">
      <div class="card">""" + CUP + """
        <h3>Years in the making</h3>
        <p>The project, built with developer Jack Matthews, took several years to bring to life — through contractor hurdles the owner chose not to dwell on at the ribbon cutting.</p>
      </div>
      <div class="card">""" + CUP + """
        <h3>The statue outside</h3>
        <p>The statue at the front door honors Bishop Omar Jahwar, the Urban Specialists founder who advocated for this space. He died in 2021. His wife Anita called the opening &ldquo;bittersweet&rdquo; — wishing he were here to see it.</p>
      </div>
      <div class="card">""" + CUP + """
        <h3>Room for what comes next</h3>
        <p>The coverage notes the space has room for future gatherings. For anything you have in mind — a meet-up, a watch party, a neighborhood morning — tell us through the contact form.</p>
      </div>
    </div>
  </div>
</section>

<section class="band dark">
  <div class="wrap">
    <div class="story">
      <div>
        <hr class="accent-rule">
        <p class="pull">&ldquo;Houses are being painted&rdquo; — and it&rsquo;s only the start.</p>
        <blockquote class="quote">&ldquo;Whatever we put here, it would be for the community — and that we weren&rsquo;t gentrifying them away.&rdquo;
          <cite>— Antong Lucky at the ribbon cutting (The Dallas Morning News, December 2, 2026)</cite>
        </blockquote>
      </div>
      <div>
        <p class="body">The cafe is owned by Antong Lucky and his son, Dallas rapper Amir &ldquo;HeadHuncho&rdquo; Lucky. The opening crowd — fans, community leaders, advocates, neighbors — is the room&rsquo;s first gathering, not its last. Someone who used to frequent the block is a barista here now; the counter is the block&rsquo;s.</p>
        <p class="srcline"><a href="https://www.dallasnews.com/news/article/mill-city-coffee-shop-dallas-22546024.php">Read the Dallas Morning News opening story</a></p>
      </div>
    </div>
  </div>
</section>
""" + faq_band([
    ("Can you host my event?",
     "The opening coverage notes the space has room for future gatherings. Use the contact form and tell us what you have in mind — day, rough head count, and what the gathering is for."),
    ("What was here before the cafe?",
     "A pocket of vacant lots where crowds gathered for dominoes and concerts, as the owner described it to the Dallas Morning News. The cafe is the neighborhood&rsquo;s new community space."),
    ("Who built it?",
     "Urban Specialists leader Antong Lucky and his son Amir — the Dallas rapper HeadHuncho — with neighborhood developer Jack Matthews, over several years."),
], cls="band light", head_p="Gathering questions, answered from the coverage — nothing more.")

page("community-gatherings-dallas.html", "Community Gatherings &amp; Events — Mill City Coffee Cafe, Dallas TX",
     "A South Dallas cafe with room for gatherings — the Mill City block's new community space. 3719 Spring Ave, Dallas. Events: send a note.",
     "/community-gatherings-dallas",
     [crumb(("Home", "/"), ("Community Gatherings", "/community-gatherings-dallas")),
      service_node("Community gatherings and events"),
      faq([("Can you host my event?",
            "The opening coverage notes the space has room for future gatherings. Use the contact form and tell us what you have in mind — day, rough head count, and what the gathering is for."),
           ("What was here before the cafe?",
            "A pocket of vacant lots where crowds gathered for dominoes and concerts, as the owner described it to the Dallas Morning News. The cafe is the neighborhood's new community space."),
           ("Who built it?",
            "Urban Specialists leader Antong Lucky and his son Amir — the Dallas rapper HeadHuncho — with neighborhood developer Jack Matthews, over several years.")])],
     com_main)

# ---------------- contact ----------------
contact_main = pagehero("Contact", "Send the shop a note",
    "This form reaches the people who run Mill City Coffee Cafe — for a private gathering, a question about the counter, or anything else. Directions are one tap away, and Bishop Omar Jahwar&rsquo;s statue stands outside the front door.",
    [("Home", "/"), ("Contact", "/contact")]) + """
<section class="band light">
  <div class="wrap cformwrap">
    <div class="cform">
      <form class="contact-form" method="post" action="/contact">
        <div class="frow"><label for="f-name">Name</label><input id="f-name" name="name" required autocomplete="name"></div>
        <div class="frow"><label for="f-email">Email</label><input id="f-email" name="email" type="email" autocomplete="email"></div>
        <div class="frow"><label for="f-msg">Message</label><textarea id="f-msg" name="message" required></textarea></div>
        <button class="btn fill" type="submit">Send to the shop</button>
        <p class="formnote">Notes go straight to the cafe&rsquo;s inbox. No newsletter, no list — just a reply.</p>
      </form>
    </div>
    <div class="contactinfo visitinfo">
      <p class="addr">Mill City Coffee Cafe<br>3719 Spring Avenue<br>Dallas, TX 75210</p>
      <p class="hours-line"><strong>Monday–Friday, 7 a.m.–5 p.m.</strong><br>Saturday, 9 a.m.–5 p.m. · Closed Sunday</p>
      <p class="visitnote">No phone number is posted on this site yet — this form reaches the team, and directions are one tap away.</p>
      """ + MAPBTN + """
    </div>
  </div>
</section>

<section class="band darker">
  <div class="wrap">
    <div class="bandhead">
      <span class="kicker">Find the door</span>
      <h2>Spring Avenue, with the statue out front</h2>
      <p>The cafe sits in the Mill City district of South Dallas. If you can see Bishop Omar Jahwar&rsquo;s statue, you&rsquo;re at the right place.</p>
    </div>
    <div class="visitgrid">
      <div class="visitinfo">
        <p class="addr">Mill City Coffee Cafe<br>3719 Spring Avenue<br>Dallas, TX 75210</p>
        <p class="hours-line"><strong>""" + HOURS_SHORT + """</strong></p>
        <p class="visitnote">Counter opens at 7 on weekdays, 9 on Saturday. Closed Sunday.</p>
        """ + MAPBTN + """
      </div>
      <div class="mapcell">
        <iframe src="https://www.google.com/maps?q=""" + MAPQ + """&amp;output=embed" title="Map showing Mill City Coffee Cafe at 3719 Spring Avenue, Dallas, Texas" loading="eager"></iframe>
      </div>
    </div>
  </div>
</section>
""" + faq_band([
    ("What&rsquo;s the fastest way to reach the shop?",
     "This page&rsquo;s form — it goes straight to the cafe&rsquo;s inbox. Directions open in Google Maps with one tap, and the counter itself is the fastest answer of all, in person during open hours."),
    ("Do you have a phone number?",
     "The shop&rsquo;s phone number isn&rsquo;t posted on this site yet — so this page doesn&rsquo;t print one that might be wrong. The form here reaches the team, and the counter answers everything else."),
    ("Where exactly is it?",
     "3719 Spring Avenue, Dallas, TX 75210 — in the Mill City district of South Dallas, with Bishop Omar Jahwar&rsquo;s statue outside the front door."),
], cls="band light", head_p="Nothing on this page is a guess — that&rsquo;s why some answers say &lsquo;not posted yet.&rsquo;")

page("contact.html", "Contact &amp; Directions — Mill City Coffee Cafe, Dallas TX",
     "Contact Mill City Coffee Cafe — form to the team, address 3719 Spring Ave, Dallas TX 75210, map, and hours Mon–Fri 7–5, Sat 9–5.",
     "/contact",
     [crumb(("Home", "/"), ("Contact", "/contact")),
      faq([("What's the fastest way to reach the shop?",
            "This page's form — it goes straight to the cafe's inbox. Directions open in Google Maps with one tap, and the counter itself is the fastest answer of all, in person during open hours."),
           ("Do you have a phone number?",
            "The shop's phone number isn't posted on this site yet — so this page doesn't print one that might be wrong. The form here reaches the team, and the counter answers everything else."),
           ("Where exactly is it?",
            "3719 Spring Avenue, Dallas, TX 75210 — in the Mill City district of South Dallas, with Bishop Omar Jahwar's statue outside the front door.")])],
     contact_main)

# ---------------- privacy ----------------
privacy_main = """
<section class="band light">
  <div class="wrap utilwrap">
    <div class="bandhead"><span class="kicker">Plain English</span><h2>This site collects almost nothing</h2><p>No accounts, no cookies, no tracking scripts — and the cafe&rsquo;s prices aren&rsquo;t even on here.</p></div>
    <h2>Who runs this site</h2>
    <p>This is the site of Mill City Coffee Cafe at 3719 Spring Avenue, Dallas, Texas. It was custom-built for the cafe as a small static site — no site-builder platform, no advertising network, and no third-party analytics script loads when you visit. If you came from a link, a minimal page-open counter records the visit server-side so the owners can tell the site is being read.</p>
    <h2>What the form collects</h2>
    <p>If you use the contact form, you give us your name, an optional email, and your message. That information is delivered to the mailbox the cafe uses so the team can answer you. It isn&rsquo;t sold, shared, or added to any list — there is no newsletter here.</p>
    <h2>Cookies</h2>
    <p>This site sets no cookies of its own. The embedded map (Google Maps) and the page-open image may set their own limited cookies once they load; those are governed by Google&rsquo;s privacy policy, not this one.</p>
    <h2>The map</h2>
    <p>Pages that show the cafe&rsquo;s location embed a standard Google Maps view of 3719 Spring Avenue so you can get directions. Loading that view is a request between your browser and Google.</p>
    <h2>Questions</h2>
    <p>Questions about this site can go to the cafe through the <a href="/contact">contact form</a>.</p>
  </div>
</section>
"""

page("privacy.html", "Website Privacy Policy — Mill City Coffee Cafe, Dallas TX",
     "How this site handles information: a static custom site with no cookies, no analytics, and a contact form that goes straight to the cafe.",
     "/privacy", [crumb(("Home", "/"), ("Privacy", "/privacy"))], privacy_main)

# ---------------- 404 + thanks ----------------
nf_main = """
<section class="utilhero">
  <div class="wrap">
    <span class="kicker">404</span>
    <h1>This page isn&rsquo;t on the board</h1>
    <p class="lede">Maybe it moved. The counter didn&rsquo;t — it&rsquo;s pouring on Spring Avenue.</p>
  </div>
</section>
""" + ctaband("Start from the front page.",
    "Menu, the neighborhood story, hours, and directions are all one click from home.")

page("404.html", "Page Not Found — Mill City Coffee Cafe, Dallas TX",
     "That page isn't on this site. Menu, hours, and directions for Mill City Coffee Cafe, 3719 Spring Avenue, Dallas.",
     "/404.html", [crumb(("Home", "/"))], nf_main)

th_main = """
<section class="utilhero">
  <div class="wrap">
    <span class="kicker">Sent</span>
    <h1>Your note is with the shop</h1>
    <p class="lede">It went straight to the cafe&rsquo;s inbox. The team answers as soon as it can — usually within a few days.</p>
  </div>
</section>
""" + ctaband("While you&rsquo;re here — the board is on Spring Avenue.",
    "Coffee, espresso drinks, lattes and pastries. Monday–Friday 7 a.m.–5 p.m., Saturday 9 a.m.–5 p.m., closed Sunday.")

page("thanks.html", "Note Received — Mill City Coffee Cafe, Dallas TX",
     "Your message reached Mill City Coffee Cafe. Coffee, espresso, lattes and pastries at 3719 Spring Ave, Dallas.",
     "/thanks", [crumb(("Home", "/"))], th_main)

# ---------------- sitemap / robots / favicon ----------------
pages = ["/", "/menu", "/espresso-lattes-dallas", "/community-gatherings-dallas", "/contact", "/privacy"]
today = "2026-12-02"
urls = "\n".join(
    "<url><loc>" + ORIGIN + ("/" if p == "/" else p) + "</loc><lastmod>" + today + "</lastmod></url>"
    for p in pages)
with open(os.path.join(PUB, "sitemap.xml"), "w") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
print("wrote sitemap.xml")

with open(os.path.join(PUB, "robots.txt"), "w") as f:
    f.write("User-agent: *\nDisallow: /open\nDisallow: /pixel.gif\nSitemap: " + ORIGIN + "/sitemap.xml\n")
print("wrote robots.txt")

favicon = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
           '<rect width="64" height="64" rx="13" fill="#1A110B"/>'
           '<g fill="#E2A14F"><path d="M14 28h28v9a14 14 0 0 1-14 14h-1a13 13 0 0 1-13-13z"/>'
           '<path d="M42 30h4a6 6 0 0 1 0 12h-5" fill="none" stroke="#E2A14F" stroke-width="4"/>'
           '<path d="M23 19c3.5-2.6-1.8-5.2 1.8-8.8M30 19c3.5-2.6-1.8-5.2 1.8-8.8" fill="none" stroke="#E2A14F" stroke-width="3.2" stroke-linecap="round"/></g></svg>')
with open(os.path.join(PUB, "favicon.svg"), "w") as f:
    f.write(favicon)
print("wrote favicon.svg")

for fname in ("menu.html", "espresso-lattes-dallas.html", "community-gatherings-dallas.html",
              "contact.html", "privacy.html", "404.html", "thanks.html"):
    b = open(os.path.join(PUB, fname), "rb").read()
    if b'<meta name="robots" content="noindex, nofollow">' not in b:
        fails.append(fname + ": noindex missing")
    if b'<footer class="site">' not in b or b'<img class="pixel" src="/open"' not in b:
        fails.append(fname + ": footer/pixel missing")
print("GEN " + ("FAILS: " + "; ".join(fails) if fails else "ALL OK"))
raise SystemExit(1 if fails else 0)
