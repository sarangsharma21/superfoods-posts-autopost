# SuperfoodsCo — Automated Daily Instagram Posting Agent

Publishes 1 post per day at **5:00 PM IST (11:30 UTC)** from `queue.json` to the **SuperfoodsCo** Instagram Professional account using GitHub Actions and the official Instagram Graph API.

## Project Structure

- `superfoods posts/` — 50 pre-rendered `1080x1080` sRGB JPEG posts + `captions_and_hashtags.md`.
- `queue.json` — Ordered queue of all 50 posts (20 Health Awareness, 15 Marketing, 15 Recipes) with captions, alt text, and publish status.
- `posts/raw/` & `posts/ready/` — Drop any future raw PNG/JPG/WebP designs in `posts/raw/`; `prepare_images.py` converts them to Instagram-compliant JPEGs automatically.
- `auto_caption.py` — Generates captions & hashtags automatically for newly added images without captions.
- `publish_agent.py` — Validates images, checks the daily IST schedule, publishes via Instagram Graph API, and updates `queue.json`.
- `.github/workflows/autopost.yml` — Runs daily at **5:00 PM IST (`30 11 * * *`)**, plus manual dry-run / live dispatch.
- `.github/workflows/refresh-token.yml` — Monthly token refresh helper for 60-day Instagram Login tokens.

## Required GitHub Secrets

Add these in **Settings → Secrets and variables → Actions**:
- `IG_USER_ID` — Instagram Professional (Business/Creator) numeric User ID
- `IG_ACCESS_TOKEN` — Long-lived Instagram Login token (`IG...`) or Meta System User token (`EA...`)
- *(Optional)* `GH_PAT` — Fine-grained GitHub PAT with Secrets read/write if using 60-day `IG...` tokens for automatic monthly refresh
- *(Optional)* `GEMINI_API_KEY` — For AI vision captioning of future newly added images

## Local Commands

```powershell
python prepare_images.py
python publish_agent.py --dry-run
python publish_agent.py --dry-run --post-id post_01
```
