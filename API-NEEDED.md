# Data the engineering team needs to provide

These parts of the site currently show **made-up or hand-copied data**. Each one needs an API (or a backend endpoint) before launch. In the code, each spot is marked with a comment that starts with `API-NEEDED [API-xx]`. To find them all:

```
grep -n "API-NEEDED \[" *.jsx
```

Every language (EN, TH, ID, VN) uses the same JSX files, so one API serves all four. Text labels stay in `content/pages/<page>/<lang>.json`, and only the data changes.

## Live platform data

| ID | Page and section | File (search for the ID) | Shows now | Data needed |
|---|---|---|---|---|
| API-01 | Homepage hero: "Payout Completed" card | `ia-bundle.jsx` (`HERO_PAYOUTS`) | 8 mock brands and amounts, rotated at random | Recent real payouts: brand, amount, currency, newest first (~10). **Anonymised**: no publisher names or IDs. |
| API-02 | Homepage hero: "Sales Driven, last 30 days" | `ia-bundle.jsx` (`HeroSales`) | Fixed 15,612,881, plus a random amount every 4–6 s | Total sales in the last 30 days (USD) and a recent rate, so the counter can keep ticking between refreshes |
| API-03 | Homepage: Live Brand Directory ("See what's live right now") | `ia-bundle.jsx` (`LIVE_BRANDS`) | 6 mock brands with made-up rates and publisher counts; the filter shuffles them | Offers per category: brand, logo, photo, max commission %, publishers promoting, "New" flag, link (~6 per category) |

## Blog content (WordPress)

| ID | Page and section | File | Shows now | Data needed |
|---|---|---|---|---|
| API-07 | Homepage: "From the Involve blog" | `ia-bundle.jsx` (`BLOG_PUB`, `BLOG_ADV`) | 3 fixed posts per audience, all linking to involve.asia/blog/ | 3 newest posts per audience (Publisher / Advertiser): title, featured image, URL |

## Forms

| ID | Page | File | Does now | Needed |
|---|---|---|---|---|
| API-09 | Get Started: advertiser lead form | `get-started.jsx` | Nothing (submit is blocked) | Endpoint that receives the form and sends it to Sales/CRM, with success and error responses |
| API-10 | Earnings Estimate: website URL form | `earnings-estimate.jsx` | Nothing (submit is blocked) | Endpoint that returns an estimate, or the next step (e.g. sign-up with the URL prefilled). Needs a product decision first. |

## Not needed for now

- **Platform totals** (1,000,000+ publishers, 500+ brands, $270M+ commissions paid, $3.2B+ sales) stay as fixed numbers and are updated by hand. They don't need an API.
- **Bonus Campaign, Fast Validation Offers and the Blog page** are hidden for now. Nothing links to them, they are noindex, and they're kept out of the sitemap (see `is_draft` in `build-seo.py`). Their data needs (live campaign offers, the fast-validation list, blog category feeds) come back if those pages do. The site's Blog links point to the live blog at involve.asia/blog/ until then.

## Deliberately not marked

These show sample numbers on purpose, as illustrations of the dashboard, and don't need an API:

- The floating UI cards on page heroes, such as "Conversion Rate 12%", "Payout Received + $48" and "918 conversions found". They appear on the homepage steps, For Publishers, For Advertisers and the product pages.
- Case studies, testimonials, award logos and brand logo strips. These are editorial content and are updated by hand.
- Example figures in FAQ answers, such as the 4.2% commission and 10 working days.
