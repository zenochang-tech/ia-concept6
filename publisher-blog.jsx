/* ============================================================================
   publisher-blog.jsx — "Publisher Blog" (the live involve.asia/publisher-blog/ page), rebuilt in our
   design system. Ported from the Next.js staging repo (ia_corporate, src/views/blog-hub), which itself
   reuses the /blog/ listing's parts: the honeycomb hero (without the two-door scene), the sticky
   category bar and the sideways-scrolling rows, plus the shared closing CTA.
   Posts are PLACEHOLDERS copied from the staging page (slug, featured image, category); cards link to
   the live involve.asia articles. Copy, including the post titles (zipped with PUB_ROWS by index),
   lives in content/pages/publisher-blog/<lang>.json. Loads AFTER ia-shared.jsx and ia-sections.jsx.
   ============================================================================ */

const { Nav, Footer, Arrow, BackToTop, useSmoothScroll, useScrollReveal, FinalCta, useCopy } = window;
const PB_SITE = 'https://involve.asia';
const PB_BLOG = PB_SITE + '/blog/';

/* ---------- Hero honeycomb (shared hero art, see useHeroDecoArt in ia-shared.jsx) ---------- */
function PbHexField() {
  const { paths, W, H, transform } = window.useHeroDecoArt();
  const svgRef = React.useRef(null);
  window.useHexPush(svgRef, paths);
  const pad = 0.12;
  const vb = `${-W * pad} ${-H * pad} ${W * (1 + 2 * pad)} ${H * (1 + 2 * pad)}`;
  return (
    <svg ref={svgRef} className="bh-hexfield" viewBox={vb} preserveAspectRatio="xMidYMid slice" aria-hidden="true">
      <g fill="var(--warm-100)" transform={transform}>{paths.map((d, i) => <path key={i} className="hx" d={d} />)}</g>
    </svg>
  );
}

function PbHero({ c }) {
  return (
    <section id="blog-hero" className="bh-sec">
      <div className="bh-honey" aria-hidden="true"><PbHexField /></div>
      <div className="wrap bh-wrap">
        <span className="pb-tag" data-reveal>{c.tag}</span>
        <h1 className="bh-title" data-reveal>{c.title}</h1>
        <p className="bh-sub" data-reveal data-reveal-delay="1">{c.sub}</p>
      </div>
      <style>{`
        .bh-sec{ position:relative; overflow:hidden; background:var(--warm-50); padding:clamp(44px,8vh,92px) 0 clamp(56px,9vh,104px); text-align:center; }
        .bh-honey{ position:absolute; left:0; top:-75px; width:100%; height:calc(358px + 6.27vw); z-index:0; pointer-events:none; }
        @media (max-width:900px){ .bh-honey{ height:calc(559px - 16vw); } }
        @media (max-width:600px){ .bh-honey{ height:calc(760px - 50vw); } .bh-honey .bh-hexfield{ left:56%; } }
        .bh-hexfield{ position:absolute; inset:0; width:100%; height:100%;
          -webkit-mask-image:radial-gradient(120% 100% at 50% 30%, #000 0%, #000 40%, transparent 76%);
          mask-image:radial-gradient(120% 100% at 50% 30%, #000 0%, #000 40%, transparent 76%); }
        .bh-wrap{ position:relative; z-index:1; }
        .pb-tag{ display:inline-block; margin-bottom:18px; font:600 12px/1 var(--font-body); padding:6px 10px; border-radius:var(--r-full);
          background:var(--ember-tint); color:var(--ember-dark); }
        .bh-title{ margin:0 auto; max-width:840px; font-size:clamp(30px,4.8vw,56px); line-height:1.06; letter-spacing:-.03em; color:var(--warm-900); }
        .bh-sub{ margin:20px auto 0; max-width:700px; font:400 16px/1.5 var(--font-body); color:var(--warm-600); }
        @media (max-width:700px){ .bh-sec{ text-align:left; } .bh-title, .bh-sub{ margin-left:0; } }
      `}</style>
    </section>
  );
}

/* ---------- Category bar — jumps to the rows below (same as blog.jsx) ---------- */
function PbCatBar({ cats, label }) {
  const [on, setOn] = React.useState(cats[0].id);
  React.useEffect(() => {
    const els = cats.map((x) => document.getElementById(x.id)).filter(Boolean);
    const io = new IntersectionObserver((ents) => {
      const vis = ents.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
      if (vis[0]) setOn(vis[0].target.id);
    }, { rootMargin: '-140px 0px -55% 0px' });
    els.forEach((el) => io.observe(el));
    return () => io.disconnect();
  }, []);
  // keep the active category visible when the bar scrolls sideways (mobile)
  const wrapRef = React.useRef(null);
  React.useEffect(() => {
    const wrap = wrapRef.current, link = wrap && wrap.querySelector('.bc-link.on');
    if (!link || wrap.scrollWidth <= wrap.clientWidth) return;
    wrap.scrollTo({ left: link.offsetLeft - (wrap.clientWidth - link.offsetWidth) / 2, behavior: 'smooth' });
  }, [on]);
  return (
    <nav className="bc-bar" aria-label={label}>
      <div className="wrap bc-wrap" ref={wrapRef}>
        {cats.map((x) => (
          <a key={x.id} href={`#${x.id}`} className={'bc-link' + (on === x.id ? ' on' : '')} aria-current={on === x.id ? 'true' : undefined}>{x.label}</a>
        ))}
      </div>
      <style>{`
        .bc-bar{ position:sticky; top:63px; z-index:20; background:rgba(250,250,248,.94); backdrop-filter:blur(8px); -webkit-backdrop-filter:blur(8px); border-bottom:1px solid var(--warm-200); }
        .bc-wrap{ position:relative; display:flex; justify-content:center; gap:4px; overflow-x:auto; scrollbar-width:none; }
        .bc-wrap::-webkit-scrollbar{ display:none; }
        .bc-link{ flex:none; position:relative; padding:16px 14px; font:600 14px/1 var(--font-body); color:var(--warm-600); text-decoration:none; white-space:nowrap; transition:color .15s ease; }
        .bc-link:hover{ color:var(--warm-900); }
        .bc-link.on{ color:var(--warm-900); }
        .bc-link.on::after{ content:""; position:absolute; left:14px; right:14px; bottom:-1px; height:2px; background:var(--warm-900); }
        @media (max-width:700px){ .bc-wrap{ justify-content:flex-start; padding:0 8px; } .bc-link{ padding:14px 12px; font-size:13px; } }
      `}</style>
    </nav>
  );
}

/* ---------- Rows — the staging page's five rows, same order, cards and "See All" targets ---------- */
// [slug, featured image under media/blog/uploads/, category key] per post; the row label/title/description
// and the post titles come from c.rows[id] (titles zipped by index), the card's tag from c.categoryLabels
const PUB_ROWS = [
  {"id": "getting-started", "all": "/blog/category/partners/getting-started-publishers/", "posts": [["where-can-you-share-affiliate-links", "2026/03/Where-Can-You-Share-Affiliate-Links-A-Beginners-Guide.webp", "getting-started-publishers"], ["what-is-involve", "2021/12/what-is-involve-asia-affiliate-marketing.webp", "getting-started-publishers"], ["what-is-epc-in-affiliate-marketing", "2026/05/what-is-epc-in-affiliate-marketing.webp", "getting-started-publishers"], ["what-is-an-affiliate-creator", "2026/04/What-Is-an-Affiliate-Creator-Beginner-Guide-with-Involve-Asia.webp", "getting-started-publishers"], ["what-is-affiliate-marketing", "2024/03/Wordpress-blog-post-1.webp", "getting-started-publishers"], ["how-to-identify-allowed-promotion-methods", "2021/12/20210609-Feature-Image-Preferred-Promotional-Methods-min.webp", "getting-started-publishers"], ["lazada-affiliate-requirements", "2025/07/What-Are-Lazada-Affiliate-Requirements-On-Involve-Asia.webp", "getting-started-publishers"], ["what-are-affiliate-sales", "2026/04/What-Are-Affiliate-Sales-Beginner-Guide-with-Involve-Asia.webp", "getting-started-publishers"], ["what-are-affiliate-programs", "2026/04/What-Are-Affiliate-Programs.webp", "getting-started-publishers"], ["what-are-affiliate-products", "2026/04/What-Are-Affiliate-Products-Beginner-Guide-with-Involve-Asia.webp", "getting-started-publishers"]]},
  {"id": "featured-offers", "all": "/blog/category/partners/featured-offers/", "posts": [["proton-vpn-affiliate-program", "2025/06/Proton-VPN-Affiliate-Program-on-Involve-Asia-How-to-Earn-from-Cybersecurity-Referrals.webp", "featured-offers"], ["cleartrip-affiliate-program", "2025/11/Cleartrip-Affiliate-Program-on-Involve-Asia-Earn-Travel-Commissions-Worldwide.webp", "featured-offers"], ["bangkok-airways-affiliate-program", "2025/11/Bangkok-Airways-Affiliate-Program-on-Involve-Asia.webp", "featured-offers"], ["ihg-hotels-affiliate-program", "2025/09/IHG-Hotels-Affiliate-Program-on-Involve-Asia-Earn-by-Promoting-World-Class-Stays.webp", "featured-offers"], ["unipin-global-affiliate-program", "2025/08/Unipin-Global-Affiliate-Program-on-Involve-Asia.webp", "featured-offers"], ["airasia-affiliate-program", "2025/06/AirAsia-Affiliate-Program-on-Involve-Asia-Skyrocket-Your-Travel-Content-Earnings.webp", "featured-offers"], ["alibaba-affiliate-program", "2025/08/Your-Gateway-to-Global-Wholesale-Alibaba-Affiliate-Program-on-Involve-Asia-Full-Guide.webp", "featured-offers"], ["nike-affiliate-program", "2021/12/involve-asia-how-to-join-nike-affiliate-program.webp", "featured-offers"], ["lg-affiliate-program", "2025/12/how-to-join-lg-affiliate-program.webp", "featured-offers"], ["lululemon-affiliate-program", "2025/07/Lululemon-Affiliate-Program-on-Involve-Asia-Everything-You-Need-to-Know-1.webp", "featured-offers"]]},
  {"id": "content-tips", "all": "/blog/category/partners/content-and-promotion-tips/", "posts": [["how-to-do-affiliate-marketing-without-followers", "2026/03/How-to-Do-Affiliate-Marketing-Without-Followers-Beginner-Friendly-Guide.webp", "content-and-promotion-tips"], ["digital-artists-in-affiliate-marketing", "2024/01/Digital-Artists-in-Affiliate-Marketing-Feature-Image.webp", "content-and-promotion-tips"], ["affiliate-marketing-vs-influencer-marketing", "2025/04/Affiliate-Marketing-vs-Influencer-Marketing-5-Things-To-Consider-1.webp", "content-and-promotion-tips"], ["essential-tips-booking-travel-products", "2024/09/Booking-Travel-Products.webp", "content-and-promotion-tips"], ["common-mistakes-in-affiliate-marketing", "2026/04/5-Common-Mistakes-in-Affiliate-Marketing-And-How-to-Avoid-Them.webp", "content-and-promotion-tips"], ["what-is-affiliate-content", "2026/04/What-Is-Affiliate-Content-Beginner-Guide-to-Earning-with-Involve-Asia.webp", "content-and-promotion-tips"], ["how-to-make-content-for-affiliate-marketing-beginner-friendly-guide", "2026/03/How-to-Make-Content-for-Affiliate-Marketing-Beginner-Friendly-Guide.webp", "content-and-promotion-tips"], ["how-to-build-audience-trust-for-affiliate-marketing", "2026/03/Wordpress-blog-post-5-1.webp", "content-and-promotion-tips"], ["how-to-make-videos-for-affiliate-marketing", "2026/03/How-to-Make-Videos-for-Affiliate-Marketing-Beginner-Friendly-Guide.webp", "content-and-promotion-tips"], ["how-to-write-a-bio-for-affiliate-marketing", "2026/03/How-to-Write-a-Bio-for-Affiliate-Marketing-Quick-Guide.webp", "content-and-promotion-tips"]]},
  {"id": "success-stories", "all": "/blog/category/partners/success-stories-partners/", "posts": [["wendy-sharing-promo-codes-online", "2021/12/20210315-Feature-Image-for-Success-Story-MY-Great-Sales-min.webp", "success-stories-partners"], ["partner-success-story-getplus", "2024/08/Featured-Image-Partner-Success-Story-GetPluss-Affiliate-Marketing-Success.webp", "success-stories-partners"], ["kenneth-tanaka-tech-passion", "2021/12/20210326-Feature-Image-for-Success-Story-Kenneth-Tanaka-1-min.webp", "success-stories-partners"], ["philip-website-full-time", "2021/12/20210308-Feature-Image-for-Success-Story-Philip-Chew-Gin-Sing-min.webp", "success-stories-partners"], ["partner-success-story-jourimanzky", "2024/06/Featured-Image-Jourimanzkys-Success-Story.webp", "success-stories-partners"], ["raiz-invest-bridging-the-gap", "2022/12/Raiz-Invest-EN-Feature-Image.webp", "success-stories-partners"], ["partner-success-story-terence-ooi", "2024/06/Terence-Ooi-Feature-Image.webp", "success-stories-partners"], ["partner-success-story-flickstree", "2024/01/Featured-Image-Partner-Success-Story-Flickstree-1-1024x682.webp", "success-stories-partners"], ["media-terkini", "2023/08/Success-Story-MediaTerkini.webp", "success-stories-partners"], ["my-weekend-plan-make-everyday-feel-like-saturday", "2023/05/MyWeekendPlan_FI-D03.webp", "success-stories-partners"]]},
  {"id": "fresh", "all": "/blog/category/partners/", "posts": [["miravia-affiliate-program", "2026/10/Wordpress-blog-post.webp", "featured-offers"], ["emergent-ai-affiliate-program", "2026/10/Wordpress-blog-post-14.webp", "featured-offers"], ["sharaf-dg-affiliate-program", "2025/06/image-9.webp", "featured-offers"], ["trevo-affiliate-program", "2026/09/Wordpress-blog-post-10.webp", "featured-offers"], ["shopee-brazil-affiliate-program", "2026/09/Wordpress-blog-post-9.webp", "featured-offers"], ["chagee-affiliate-program", "2026/09/Wordpress-blog-post-11.webp", "featured-offers"], ["coursera-affiliate-program", "2026/09/Wordpress-blog-post-5.webp", "featured-offers"], ["shopee-food-indonesia-affiliate-program", "2026/09/Wordpress-blog-post-8.webp", "featured-offers"], ["lancome-affiliate-program", "2026/09/Wordpress-blog-post-2.webp", "featured-offers"], ["affiliate-marketing-payment-methods", "2026/09/Wordpress-blog-post-13.webp", "getting-started-publishers"]]}
];

const PbChevron = ({ dir }) => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={dir < 0 ? 'M15 6l-6 6 6 6' : 'M9 6l6 6-6 6'} />
  </svg>
);
function PbRow({ row, alt, c, labels }) {
  const rowRef = React.useRef(null);
  const [edge, setEdge] = React.useState({ start: true, end: false });
  const sync = React.useCallback(() => {
    const el = rowRef.current; if (!el) return;
    setEdge({ start: el.scrollLeft < 4, end: el.scrollLeft + el.clientWidth > el.scrollWidth - 4 });
  }, []);
  React.useEffect(() => {
    sync();
    window.addEventListener('resize', sync);
    return () => window.removeEventListener('resize', sync);
  }, [sync]);
  const page = (dir) => { const el = rowRef.current; if (el) el.scrollBy({ left: dir * el.clientWidth * 0.9, behavior: 'smooth' }); };
  const name = row.label.toLowerCase();
  return (
    <section id={row.id} className={'br-sec br-pub' + (alt ? ' br-alt' : '')}>
      <div className="wrap">
        <div className="br-head" data-reveal>
          <div className="br-headtxt">
            <span className="br-tag">{row.label}</span>
            <h2 className="br-title">{row.title}</h2>
            {row.d && <p className="pb-d">{row.d}</p>}
          </div>
          <div className="br-ctrl">
            <a href={PB_SITE + row.all} className="br-all">{c.seeAll} <Arrow s={15} /></a>
            <button type="button" className="br-nav" aria-label={c.prev.replace('{label}', name)} onClick={() => page(-1)} disabled={edge.start}><PbChevron dir={-1} /></button>
            <button type="button" className="br-nav" aria-label={c.next.replace('{label}', name)} onClick={() => page(1)} disabled={edge.end}><PbChevron dir={1} /></button>
          </div>
        </div>
        <div className="br-row" ref={rowRef} onScroll={sync}>
          {row.posts.map(([t, slug, img, cat]) => (
            <a key={slug} href={`${PB_BLOG}${slug}/`} className="br-card">
              <span className="br-img"><img src={`media/blog/uploads/${img}`} alt="" width="768" height="512" loading="lazy" /></span>
              <span className="br-body">
                {labels[cat] && <span className="br-cat">{labels[cat]}</span>}
                <span className="br-t">{t}</span>
                <span className="br-more">{c.readMore} <Arrow s={14} /></span>
              </span>
            </a>
          ))}
        </div>
      </div>
    </section>
  );
}
// Same as blog.jsx's row styles, plus the row description (.pb-d) the publisher blog adds under each title.
const PB_ROW_CSS = `
        .br-sec{ background:var(--warm-50); padding:clamp(48px,8vh,88px) 0; scroll-margin-top:112px; }
        .br-sec.br-alt{ background:var(--warm-100); }
        .br-head{ display:flex; align-items:flex-end; justify-content:space-between; gap:16px 32px; flex-wrap:wrap; }
        .br-tag{ display:inline-block; font:600 12px/1 var(--font-body); padding:6px 10px; border-radius:var(--r-full); }
        .br-pub .br-tag{ background:var(--ember-tint); color:var(--ember-dark); }
        .br-title{ margin-top:12px; font-size:clamp(24px,3vw,34px); line-height:1.1; letter-spacing:-.02em; color:var(--warm-900); max-width:640px; }
        .pb-d{ margin-top:10px; max-width:640px; font:400 15px/1.5 var(--font-body); color:var(--warm-600); }
        .br-ctrl{ display:flex; align-items:center; gap:8px; }
        .br-all{ display:inline-flex; align-items:center; gap:6px; margin-right:8px; font:600 14px/1 var(--font-body); color:var(--warm-900); text-decoration:none; }
        .br-all svg{ transition:transform .2s ease; }
        .br-all:hover svg{ transform:translateX(3px); }
        .br-nav{ width:40px; height:40px; display:inline-flex; align-items:center; justify-content:center; border:1px solid var(--warm-200); border-radius:var(--r-md);
          background:#fff; color:var(--warm-900); cursor:pointer; transition:background .15s ease, border-color .15s ease, color .15s ease; }
        .br-nav:hover:not(:disabled){ background:var(--warm-100); border-color:var(--warm-300); }
        .br-nav:disabled{ color:var(--warm-300); cursor:default; }
        .br-row{ margin-top:clamp(24px,3.4vh,36px); display:grid; grid-auto-flow:column; grid-auto-columns:calc((100% - 3 * 16px) / 4); gap:16px;
          overflow-x:auto; scroll-snap-type:x mandatory; overscroll-behavior-x:contain; scrollbar-width:none; padding:2px 2px 8px; margin-left:-2px; margin-right:-2px; }
        .br-row::-webkit-scrollbar{ display:none; }
        .br-card{ scroll-snap-align:start; display:flex; flex-direction:column; min-width:0; background:#fff; border:1px solid var(--warm-200); border-radius:var(--r-lg);
          overflow:hidden; box-shadow:var(--shadow-sm); text-decoration:none; transition:box-shadow .2s ease, border-color .2s ease; }
        .br-card:hover{ box-shadow:var(--shadow-card-hover); border-color:var(--warm-300); }
        .br-img{ display:block; aspect-ratio:3 / 2; background:var(--warm-150); overflow:hidden; }
        .br-img img{ display:block; width:100%; height:100%; object-fit:cover; }
        .br-body{ flex:1; display:flex; flex-direction:column; padding:16px 18px 18px; }
        .br-cat{ font:600 12px/1.2 var(--font-body); }
        .br-pub .br-cat{ color:var(--ember-dark); }
        .br-t{ margin-top:8px; font:600 16px/1.4 var(--font-body); color:var(--warm-900);
          display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
        .br-more{ margin-top:auto; padding-top:16px; display:inline-flex; align-items:center; gap:6px; font:600 13px/1 var(--font-body); color:var(--warm-900); }
        .br-more svg{ transition:transform .2s ease; }
        .br-card:hover .br-more svg{ transform:translateX(3px); }
        @media (max-width:1000px){ .br-row{ grid-auto-columns:calc((100% - 2 * 16px) / 3); } }
        @media (max-width:700px){
          .br-head{ align-items:flex-start; }
          .br-nav{ display:none; }
          .br-ctrl{ order:2; }
          /* full-bleed swipe row: 1 card + a peek of the next */
          .br-row{ grid-auto-columns:78%; gap:12px; margin-left:-20px; margin-right:-20px; padding:2px 20px 8px; scroll-padding-left:20px; scroll-snap-type:x proximity; }
          .br-t{ font-size:15px; }
        }`;

function PublisherBlogApp() {
  useSmoothScroll();
  useScrollReveal();
  const c = useCopy('publisher-blog');
  const rows = PUB_ROWS.map((x) => {
    const copy = c.rows[x.id];
    return { ...x, ...copy, posts: x.posts.map(([slug, img, cat], j) => [copy.posts[j], slug, img, cat]) };
  });
  return (
    <React.Fragment>
      <Nav getStartedTone="pub" />
      <main>
        <PbHero c={c.hero} />
        {/* the category bar is sticky only while the rows are on screen */}
        <div className="bl-cats">
          <PbCatBar cats={rows} label={c.catBar.ariaLabel} />
          {rows.map((x, i) => <PbRow key={x.id} row={x} alt={i % 2 === 1} c={c.row} labels={c.categoryLabels} />)}
          <style>{PB_ROW_CSS}</style>
        </div>
        <FinalCta title={c.cta.title} sub={c.cta.sub} label={c.cta.label} href={c.cta.href} />
      </main>
      <Footer />
      <BackToTop />
    </React.Fragment>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<PublisherBlogApp />);
