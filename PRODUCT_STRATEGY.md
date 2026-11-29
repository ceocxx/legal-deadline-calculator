# CaseGuard — Free Federal Court Deadline Calculator

## Product Name
**CaseGuard** — chosen for:
- **Short** (3 syllables, 8 letters) — fits under an app icon
- **Memorable** — "docket" signals legal, "IQ" signals intelligence/automation
- **Brandable** — not descriptive (like "Legal Deadline Calculator"), can grow into a platform
- **Sayable** — "Docket-I-Q" is easy to say on a call
- **Ownable** — no major competitor uses this exact name in legal tech
- **Scalable** — "CaseGuard" can expand to state courts, international courts, or any docketing domain

**Name verification needed (user must do):**
1. Check .com availability at namecheap.com or godaddy.com
2. Search USPTO TESS database for "CaseGuard" in Class 42 (software/SaaS)
3. Check social handles (@caseguard on X, Instagram, LinkedIn)
4. Google search for existing "CaseGuard" usage

**If .com is taken:** Alternatives in order of preference:
1. caseguard.io (acceptable for B2B SaaS)
2. getcaseguard.com
3. caseguard.app
4. trycaseguard.com

## Hosting / Deployment

### Option 1: Render.com (RECOMMENDED — free tier)
- Free tier: 750 hours/month (enough for 1 web service)
- Auto-deploys from GitHub on push
- Free SSL certificate
- Custom domain support (caseguard.com)
- SQLite works on free tier (ephemeral disk — data resets on redeploy, OK for MVP)
- **Limitation:** Free tier sleeps after 15 min inactivity (cold start ~30s)

### Option 2: Railway (free tier)
- Free tier: $5/month credit (enough for small app)
- No sleep on free tier
- Better for SQLite (persistent disk)
- Auto-deploys from GitHub

### Option 3: Fly.io (free tier)
- Free tier: 3 shared VMs
- Persistent volumes for SQLite
- Global edge deployment (faster worldwide)
- More complex setup

### Recommended: Render.com
- Easiest setup (connect GitHub → deploy)
- Free tier sufficient for MVP
- Upgrade to $7/mo paid tier when revenue justifies it (no sleep, persistent disk)

### Deployment files
- `render.yaml` — Render deployment config
- `Procfile` — Process definition
- `runtime.txt` — Python version
- `.env.example` — Environment variables template

## Global Handling — HONEST STATUS

### What's global-ready NOW:
- ✅ Web app works from any country (no geo-blocking)
- ✅ SEO content targets global search (English)
- ✅ Chatbot works for any user
- ✅ No payment processing yet (no geo restrictions)

### What's NOT global-ready:
- ❌ US federal courts only (no state courts, no international courts)
- ❌ English only (no localization)
- ❌ No timezone handling for non-US users
- ❌ No GDPR compliance (needed for EU users)
- ❌ No international payment processing

### Global expansion plan:
1. **Phase 1 (US only):** Federal courts → state courts (CA, NY, TX, FL)
2. **Phase 2 (English-speaking):** UK courts, Canadian courts, Australian courts
3. **Phase 3 (Localized):** Spanish (Mexico, Spain), French (Canada, France), German
4. **Phase 4 (Global):** Full international court rules engine

### Agent Status — HONEST
| Agent | Code Exists | Running? | What's Needed |
|---|---|---|---|
| SEO content generator | ✅ | ❌ Not running | Deploy + submit sitemap to Google |
| Reddit monitor | ✅ | ❌ Not running | Reddit API credentials |
| Email outreach | ✅ | ❌ Not running | SMTP credentials (Gmail app password) |
| AI chatbot | ✅ | ✅ Working | Nothing — tested and verified |
| Analytics dashboard | ✅ | ✅ Working | Nothing — tested and verified |
| Deadline calculator | ✅ | ✅ Working | Nothing — tested and verified |

### To activate all agents:
1. Set REDDIT_CLIENT_ID + REDDIT_CLIENT_SECRET (free at reddit.com/prefs/apps)
2. Set SMTP_USER + SMTP_PASS (Gmail app password, free)
3. Set GROQ_API_KEY (free at groq.com)
4. Submit sitemap to Google Search Console (free)
5. Deploy to Render.com (free tier)
