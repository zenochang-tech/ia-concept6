#!/usr/bin/env python3
"""
Static glossary generator.

Reads one Markdown file per term from  content/glossary/<slug>.md
and writes one pre-rendered static page to  glossary-term/<slug>/index.html
(content baked into the HTML for SEO — no client-side rendering of the body).

Also writes  glossary-terms.generated.js  which exposes the list of generated
slugs on window.__GLOSSARY_LOCAL, so the glossary index (glossary.jsx) can link
locally-built terms to their real page and fall back to the live site for the rest.

Run from the deploy/ folder:   python3 build-glossary.py
Zero dependencies (standard library only).
"""
import os, re, html, glob, json

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(HERE, "content", "glossary")
OUT_DIR = os.path.join(HERE, "glossary-term")
SITE_BASE = "https://involve.asia"           # used for canonical + og:url
FONTS = ("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700"
         "&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap")

# Design tokens + base reset, copied from the site's shared head so term pages are on-brand.
TOKENS_CSS = """
:root{
  --midnight:#0F1C2E; --midnight-mid:#1A2E47; --midnight-soft:#243856;
  --midnight-light:#3D5A80; --midnight-light-tint:rgba(61,90,128,.12);
  --ember:#F05826; --ember-dark:#C43E18; --ember-light:#FF7A45; --ember-tint:rgba(240,88,38,.10);
  --warm-50:#FAFAF8; --warm-100:#F4F4F0; --warm-150:#EEEEE9; --warm-200:#E8E8E2; --warm-300:#D2D2CC;
  --warm-400:#706F6B; --warm-600:#4B4B46; --warm-800:#1F1F1A; --warm-900:#111110;
  --success:#10B981; --warning:#F59E0B; --error:#EF4444; --info:#3B82F6;
  --grad-ember:linear-gradient(135deg,#F05826,#C43E18);
  --grad-midnight:linear-gradient(135deg,#0F1C2E,#1A3251);
  --grad-midnight-light:linear-gradient(135deg,#3D5A80,#1A2E47);
  --r-sm:4px; --r-md:6px; --r-lg:8px; --r-xl:12px; --r-full:9999px;
  --shadow-sm:0 1px 3px rgba(15,28,46,.06); --shadow-md:0 4px 12px rgba(15,28,46,.08);
  --shadow-lg:0 10px 30px rgba(15,28,46,.10); --shadow-xl:0 24px 60px rgba(15,28,46,.16);
  --shadow-ember:0 8px 24px rgba(240,88,38,.22); --shadow-ml:0 8px 24px rgba(61,90,128,.22);
  --font-display:'Plus Jakarta Sans','Jakarta Fallback',-apple-system,sans-serif;
  --font-body:'Inter','Inter Fallback',-apple-system,sans-serif;
  --fast:150ms cubic-bezier(.4,0,.2,1); --base:200ms cubic-bezier(.4,0,.2,1);
  --maxw:1200px;
}
*{box-sizing:border-box;}
html{scroll-behavior:smooth;}
html.lenis,html.lenis body{height:auto;}
.lenis.lenis-smooth{scroll-behavior:auto !important;}
.lenis.lenis-stopped{overflow:hidden;}
body{margin:0; background:var(--warm-50); color:var(--warm-900); font-family:var(--font-body); font-size:16px; line-height:1.6; -webkit-font-smoothing:antialiased;}
@media (prefers-reduced-motion: reduce){ html{scroll-behavior:auto;} }
h1,h2,h3,h4{font-family:var(--font-display); font-weight:800; line-height:1.15; margin:0; letter-spacing:-.02em; color:var(--warm-900);}
p{margin:0;} a{color:inherit; text-decoration:none;} img{display:block; max-width:100%;} ul{margin:0; padding:0; list-style:none;}
:focus-visible{outline:3px solid var(--ember); outline-offset:2px; border-radius:4px;}
.wrap{max-width:var(--maxw); margin:0 auto; padding:0 32px;}
"""

# Term-page specific styles.
PAGE_CSS = """
.gt-main{ background:var(--warm-50); }
.gt-hero{ padding:clamp(40px,7vh,88px) 0 clamp(20px,3vh,32px); }
.gt-crumb{ display:inline-flex; align-items:center; gap:8px; font:600 14px/1 var(--font-body); color:var(--warm-600); }
.gt-crumb:hover{ color:var(--ember); }
.gt-crumb svg{ width:16px; height:16px; }
.gt-eyebrow{ display:block; margin-top:22px; font:700 13px/1 var(--font-body); letter-spacing:.14em; text-transform:uppercase; color:var(--ember); }
.gt-h1{ margin-top:14px; font-size:clamp(34px,5vw,56px); line-height:1.04; letter-spacing:-.03em; color:var(--warm-900); }
.gt-tldr{ margin-top:clamp(24px,4vh,36px); border-left:3px solid var(--ember); background:var(--ember-tint); border-radius:0 12px 12px 0; padding:20px 24px; max-width:760px; }
.gt-tldr b{ display:block; font:700 12px/1 var(--font-body); letter-spacing:.1em; text-transform:uppercase; color:var(--ember-dark); margin-bottom:8px; }
.gt-tldr p{ font:400 clamp(16px,1.4vw,18px)/1.6 var(--font-body); color:var(--warm-900); }
.gt-body{ padding:clamp(16px,3vh,32px) 0 clamp(48px,8vh,96px); }
.gt-body h2{ margin-top:clamp(32px,4.5vh,48px); font-size:clamp(22px,2.4vw,30px); letter-spacing:-.02em; color:var(--warm-900); }
.gt-body h3{ margin-top:clamp(24px,3vh,32px); font-size:clamp(18px,1.8vw,21px); letter-spacing:-.01em; color:var(--warm-900); }
.gt-body p{ margin-top:16px; font:400 17px/1.7 var(--font-body); color:var(--warm-600); }
.gt-body ul{ margin-top:16px; display:flex; flex-direction:column; gap:12px; }
.gt-body li{ position:relative; padding-left:26px; font:400 17px/1.6 var(--font-body); color:var(--warm-600); }
.gt-body li::before{ content:""; position:absolute; left:6px; top:11px; width:7px; height:7px; border-radius:50%; background:var(--ember); }
.gt-body strong{ color:var(--warm-900); font-weight:700; }
.gt-body a{ color:var(--ember); font-weight:600; text-decoration:underline; text-underline-offset:2px; }
.gt-body a:hover{ opacity:.82; }
.gt-related{ margin-top:clamp(32px,5vh,48px); padding-top:28px; border-top:1px solid var(--warm-200); }
.gt-related-h{ font:700 13px/1 var(--font-body); letter-spacing:.1em; text-transform:uppercase; color:var(--warm-400); }
.gt-chips{ margin-top:16px; display:flex; flex-wrap:wrap; gap:10px; }
.gt-chip{ display:inline-flex; align-items:center; gap:8px; padding:10px 16px; border:1px solid var(--warm-200); border-radius:9999px; background:#fff; font:600 14px/1 var(--font-body); color:var(--warm-900); transition:border-color .15s ease, color .15s ease; }
.gt-chip:hover{ border-color:var(--ember); color:var(--ember); }
@media (max-width:600px){ .gt-hero{ padding-top:32px; } }

/* Buttons (needed by the "Pick your side" CTA) */
.btn{ display:inline-flex; align-items:center; justify-content:center; gap:8px; font:600 15px/1 var(--font-body); border-radius:var(--r-md); border:1.5px solid transparent; padding:14px 26px; cursor:pointer; transition:background var(--fast), box-shadow var(--fast), border-color var(--fast); white-space:nowrap; text-align:center; }
.btn-primary{ background:var(--ember); color:#fff; }
.btn-primary:hover{ background:var(--ember-dark); }
.btn-advertiser{ background:var(--midnight-light); color:#fff; }
.btn-advertiser:hover{ background:var(--midnight); }

/* "Pick your side and grow with us." finale (static port of homepage HexFinaleStatic) */
.hf{ background:var(--warm-50); position:relative; overflow:hidden; }
/* top padding grows as .hf-scene shrinks (its height is clamp(420px,44vw,520px)) so the top
   honeycomb row, which sits a fixed distance above the scene centre, is never cut by the section edge */
.hf-cta{ position:relative; padding:calc(clamp(32px,4vh,56px) + (520px - clamp(420px,44vw,520px)) / 2 + 16px) 0 clamp(48px,7vh,88px); text-align:center; }
.hf-head{ position:relative; z-index:5; top:clamp(56px,8.5vh,82px); font-size:clamp(24px,3vw,34px); line-height:1.05; letter-spacing:-.01em; margin:clamp(20px,3vh,40px) auto clamp(12px,1.6vh,22px); max-width:none; white-space:nowrap; }
.hf-scene{ position:relative; width:min(1320px,100%); height:clamp(420px,44vw,520px); margin:0 auto;
  /* one pointy-top honeycomb (see ia-bundle.jsx HexFinaleStatic): --c = column incl. the half-column
     shift of odd rows, --r = row; publisher photo = col 0 row 0 */
  --hx-w:247px; --hx-g:21px; --hx-D:calc(var(--hx-w) + var(--hx-g)); --hx-x0:calc(var(--hx-D) / -2); }
.hf-honey{ position:absolute; inset:0; z-index:0; pointer-events:none; }
/* decorative tiles: flat warm-100, shaped by the rounded-hex PNG used as a mask */
.hf-combhex{ position:absolute; width:var(--hx-w); aspect-ratio:640/720; transform:translate(-50%,-50%); background:var(--warm-100);
  -webkit-mask:url('media/figma/s9-hex-g1.png') center/100% 100% no-repeat; mask:url('media/figma/s9-hex-g1.png') center/100% 100% no-repeat;
  left:calc(50% + var(--hx-x0) + var(--c) * var(--hx-D)); top:calc(50% + var(--r) * var(--hx-D) * 0.8660254); }
/* reveal: ia-shared.jsx sets html.hx-js (JS only) and toggles .is-in as the scene enters/leaves
   the viewport; hexes fade in one by one (--i), and out in reverse order */
.hx-js .hf-scene .hf-photohex, .hx-js .hf-scene .hf-combhex{ opacity:0; transition:opacity .5s ease; transition-delay:calc((7 - var(--i)) * 60ms); }
.hx-js .hf-scene.is-in .hf-photohex, .hx-js .hf-scene.is-in .hf-combhex{ opacity:1; transition-delay:calc(var(--i) * 110ms); }
@media (prefers-reduced-motion: reduce){ .hx-js .hf-scene .hf-photohex, .hx-js .hf-scene .hf-combhex{ transition:none; } }
.hf-photohex{ position:absolute; left:50%; top:50%; width:var(--hx-w); height:auto; z-index:2; filter:drop-shadow(0 18px 40px rgba(15,28,46,.16)); }
.hf-ph-pub{ transform:translate(calc(-50% + var(--hx-x0)), -50%) scaleX(-1); }
.hf-ph-adv{ transform:translate(calc(-50% + var(--hx-x0) + var(--hx-D)), -50%); }
.hf-card{ position:absolute; top:50%; transform:translateY(-50%); width:min(280px,23vw); display:flex; flex-direction:column; gap:12px; z-index:4; }
.hf-card-pub{ left:5%; align-items:flex-start; text-align:left; }
.hf-card-adv{ right:5%; align-items:flex-end; text-align:right; }
.hf-kick{ font:500 14px/1.3 var(--font-body); color:var(--ember); opacity:.85; }
.hf-kick.adv{ color:var(--midnight-light); }
.hf-kick-m{ display:none; }
.hf-ct{ font:700 clamp(24px,2.4vw,32px)/1.05 var(--font-body); color:var(--warm-900); letter-spacing:-.01em; }
.hf-cd{ font:400 16px/1.45 var(--font-body); color:var(--warm-900); opacity:.72; max-width:250px; }
.hf-card-adv .hf-cd{ margin-left:auto; }
@media (max-width:900px){
  .hf-cta{ padding:clamp(24px,4vh,44px) 20px clamp(40px,6vh,64px); }
  .hf-head{ white-space:normal; top:0; text-align:left; margin:clamp(16px,3.5vh,30px) 0 clamp(22px,4.5vh,40px); font-size:clamp(22px,6.4vw,30px); }
  .hf-scene{ height:auto; display:grid; grid-template-columns:1fr 1fr; grid-template-rows:auto auto auto;
    column-gap:clamp(14px,4vw,26px); row-gap:clamp(9px,1.8vh,13px); align-items:start; width:100%; max-width:500px; margin:0 auto; }
  .hf-honey{ display:none; }
  .hf-card .hf-kick{ display:none; }
  .hf-cd-more{ display:none; }
  .hf-kick-m{ display:block; font-size:12px; line-height:1.35; opacity:.9; }
  .hf-kick-m:not(.adv){ grid-column:1; grid-row:1; text-align:left; }
  .hf-kick-m.adv{ grid-column:2; grid-row:1; text-align:right; }
  .hf-photohex{ position:relative; left:auto; top:auto; width:100%; max-width:200px; height:auto; filter:none; z-index:2; }
  .hf-ph-pub{ grid-column:1; grid-row:2; transform:scaleX(-1); justify-self:start; }
  .hf-ph-adv{ grid-column:2; grid-row:2; transform:none; margin:0; justify-self:end; }
  .hf-card{ position:relative; top:auto; left:auto; right:auto; transform:none; width:100%; max-width:none; margin-inline:0;
    display:flex; flex-direction:column; gap:8px; margin-top:clamp(6px,1.4vh,12px); }
  .hf-card-pub{ grid-column:1; grid-row:3; align-items:flex-start; text-align:left; }
  .hf-card-adv{ grid-column:2; grid-row:3; align-items:flex-end; text-align:right; }
  .hf-ct{ font-size:clamp(20px,5.4vw,26px); }
  .hf-cd{ font-size:14px; max-width:none; opacity:.72; }
  .hf-card-adv .hf-cd{ margin-left:0; }
  .hf-card .btn{ padding:10px 16px; font-size:13px; gap:7px; margin-top:2px; }
}
"""

SCRIPTS = """
<script src="https://unpkg.com/react@18.3.1/umd/react.production.min.js" crossorigin></script>
<script src="https://unpkg.com/react-dom@18.3.1/umd/react-dom.production.min.js" crossorigin></script>
<script src="https://unpkg.com/@babel/standalone@7.29.0/babel.min.js" crossorigin></script>
<script src="https://unpkg.com/lenis@1.1.14/dist/lenis.min.js"></script>
<script type="text/babel" src="ia-shared.jsx"></script>
<script type="text/babel">
  // Mount only the shared chrome — the term content above is static HTML (crawlable).
  const { Nav, Footer, BackToTop, useSmoothScroll, useScrollReveal } = window;
  function NavChrome(){ useSmoothScroll(); useScrollReveal(); return <Nav getStartedTone="pub" />; }
  ReactDOM.createRoot(document.getElementById('nav-root')).render(<NavChrome />);
  ReactDOM.createRoot(document.getElementById('footer-root')).render(
    <React.Fragment><Footer /><BackToTop /></React.Fragment>
  );
</script>
"""


def parse_frontmatter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", text, re.S)
    if not m:
        return {}, text
    meta = {}
    for line in m.group(1).splitlines():
        line = line.strip()
        if not line or ":" not in line:
            continue
        k, v = line.split(":", 1)
        meta[k.strip()] = v.strip()
    return meta, m.group(2).strip()


def inline(md):
    """Escape text, then apply **bold** and [text](target) links."""
    out, i = [], 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", md):
        out.append(_bold(html.escape(md[i:m.start()])))
        text, target = m.group(1), m.group(2).strip()
        if target.startswith("http") or "/" in target or "." in target:
            href = target
        else:  # a bare term slug -> its glossary page (root-relative via <base>)
            href = "glossary-term/%s/" % target
        out.append('<a href="%s">%s</a>' % (html.escape(href), _bold(html.escape(text))))
        i = m.end()
    out.append(_bold(html.escape(md[i:])))
    return "".join(out)


def _bold(s):
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)


def render_body(body):
    blocks = re.split(r"\n\s*\n", body.strip())
    parts = []
    for block in blocks:
        lines = block.splitlines()
        if all(l.lstrip().startswith("- ") for l in lines if l.strip()):
            items = "".join("<li>%s</li>" % inline(l.lstrip()[2:].strip()) for l in lines if l.strip())
            parts.append("<ul>%s</ul>" % items)
        elif block.startswith("### "):
            parts.append("<h3>%s</h3>" % inline(block[4:].strip()))
        elif block.startswith("## "):
            parts.append("<h2>%s</h2>" % inline(block[3:].strip()))
        else:
            parts.append("<p>%s</p>" % inline(block.strip()))
    return "\n        ".join(parts)


def render_related(meta, titles):
    raw = meta.get("related", "").strip()
    if not raw:
        return ""
    slugs = [s.strip() for s in raw.replace("[", "").replace("]", "").split(",") if s.strip()]
    chips = "".join(
        '<a class="gt-chip" href="glossary-term/%s/">%s</a>' % (s, html.escape(titles.get(s, s.replace("-", " ").title())))
        for s in slugs
    )
    return ('<div class="gt-related"><div class="gt-related-h">Related terms</div>'
            '<div class="gt-chips">%s</div></div>' % chips)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<base href="/" />
<title>{metaTitle}</title>
<meta name="description" content="{metaDescription}" />
<link rel="canonical" href="{canonical}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{metaTitle}" />
<meta property="og:description" content="{metaDescription}" />
<meta property="og:url" content="{canonical}" />
<link rel="icon" type="image/png" sizes="32x32" href="media/brand/favicon-32.png" />
<link rel="apple-touch-icon" sizes="180x180" href="media/brand/apple-touch-icon.png" />
<link rel="preconnect" href="https://fonts.googleapis.com" />
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
<link href="{fonts}" rel="stylesheet" />
<style>{tokensCss}{pageCss}</style>
</head>
<body>
<div id="nav-root"></div>
<main class="gt-main">
  <section class="gt-hero">
    <div class="wrap">
      <a class="gt-crumb" href="glossary"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 6l-6 6 6 6"/></svg> Involve Glossary</a>
      <span class="gt-eyebrow">Glossary</span>
      <h1 class="gt-h1">{title}</h1>
      <div class="gt-tldr"><b>TL;DR</b><p>{tldr}</p></div>
    </div>
  </section>
  <section class="gt-body">
    <div class="wrap">
      <div style="max-width:760px">
        {bodyHtml}
        {relatedHtml}
      </div>
    </div>
  </section>
</main>
<section id="cta" class="hf">
  <div class="hf-cta">
    <h2 class="hf-head">Pick your side and grow with us.</h2>
    <div class="hf-scene">
      <div class="hf-honey" aria-hidden="true">
        <span class="hf-combhex" style="--c:0.5; --r:-1; --i:2"></span>
        <span class="hf-combhex" style="--c:1.5; --r:-1; --i:3"></span>
        <span class="hf-combhex" style="--c:-1.5; --r:1; --i:4"></span>
        <span class="hf-combhex" style="--c:-0.5; --r:1; --i:5"></span>
        <span class="hf-combhex" style="--c:0.5; --r:1; --i:6"></span>
        <span class="hf-combhex" style="--c:2.5; --r:1; --i:7"></span>
      </div>
      <span class="hf-kick hf-kick-m" aria-hidden="true">Influencers. Websites. App Owner.</span>
      <span class="hf-kick adv hf-kick-m" aria-hidden="true">Brands. Retailers. Enterprises.</span>
      <img class="hf-photohex hf-ph-pub" src="media/figma/s9-hex-pub.webp" alt="A publisher creating content" style="--i:0" />
      <img class="hf-photohex hf-ph-adv" src="media/figma/s9-hex-adv.webp" alt="An advertiser growing their brand" style="--i:1" />
      <div class="hf-card hf-card-pub">
        <span class="hf-kick">Creators. Content Sites. Affiliate Sites.</span>
        <h3 class="hf-ct">I'm a <br />Publisher</h3>
        <p class="hf-cd">Promote brands you love. <span class="hf-cd-more">Turn your audience or traffic into income.</span></p>
        <a href="https://app.involve.asia/v2/login" class="btn btn-primary">Start Earning <svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
      </div>
      <div class="hf-card hf-card-adv hf-right">
        <span class="hf-kick adv">Brands. Retailers. Enterprises.</span>
        <h3 class="hf-ct">I'm an <br />Advertiser</h3>
        <p class="hf-cd">Grow your sales with the right publishers. <span class="hf-cd-more">Pay only for results.</span></p>
        <a href="for-advertisers" class="btn btn-advertiser">Grow My Brand <svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M5 12h14M13 6l6 6-6 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg></a>
      </div>
    </div>
  </div>
</section>
<div id="footer-root"></div>
{scripts}
</body>
</html>
"""


def main():
    files = sorted(glob.glob(os.path.join(CONTENT_DIR, "*.md")))
    if not files:
        print("No content files in %s" % CONTENT_DIR); return
    entries = []
    for f in files:
        slug = os.path.splitext(os.path.basename(f))[0]
        meta, body = parse_frontmatter(open(f, encoding="utf-8").read())
        entries.append((slug, meta, body))
    titles = {slug: meta.get("title", slug) for slug, meta, _ in entries}

    for slug, meta, body in entries:
        title = meta.get("title", slug)
        meta_title = meta.get("metaTitle", "%s — Involve Asia Glossary" % title)
        desc = meta.get("metaDescription", meta.get("tldr", ""))
        canonical = "%s/glossary-term/%s/" % (SITE_BASE, slug)
        page = PAGE.format(
            metaTitle=html.escape(meta_title),
            metaDescription=html.escape(desc),
            canonical=html.escape(canonical),
            fonts=FONTS,
            tokensCss=TOKENS_CSS,
            pageCss=PAGE_CSS,
            title=html.escape(title),
            tldr=inline(meta.get("tldr", "")),
            bodyHtml=render_body(body),
            relatedHtml=render_related(meta, titles),
            scripts=SCRIPTS,
        )
        out_dir = os.path.join(OUT_DIR, slug)
        os.makedirs(out_dir, exist_ok=True)
        open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8").write(page)
        print("  wrote glossary-term/%s/index.html" % slug)

    # expose the generated slugs so the glossary index links them locally
    slugs = [slug for slug, _, _ in entries]
    open(os.path.join(HERE, "glossary-terms.generated.js"), "w", encoding="utf-8").write(
        "/* AUTO-GENERATED by build-glossary.py — do not edit by hand. */\n"
        "window.__GLOSSARY_LOCAL = %s;\n" % json.dumps(slugs)
    )
    print("Generated %d term page(s): %s" % (len(entries), ", ".join(slugs)))


if __name__ == "__main__":
    main()
