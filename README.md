# 🏠 ImmoCheck

### Apply for Munich apartments before everyone else does.

Munich's rental market moves in minutes. The listings worth having collect hundreds of
applicants within hours, and the viewing usually goes to someone who applied early with a
clean, complete, German-language message. Doing that by hand means refreshing ImmoScout24
all day and pasting the same application over and over.

**ImmoCheck does it for you.** It watches your inbox for new listing alerts, reads each
apartment, decides whether it's actually a fit, writes a personalized application in German,
and puts it in front of the landlord — usually while you're doing something else.

It found me my flat. I don't need it anymore, so here it is. 🍻

> ⚠️ Personal-use project shared for educational purposes. Automating these platforms may
> violate their Terms of Service — use at your own risk. See the [Disclaimer](#disclaimer).

---

## What it does for you

- **⚡ Applies fast** — a new listing goes from inbox to a finished application in seconds, unattended.
- **🎯 Filters the noise** — an LLM scores every apartment against *your* profile, so you only hear about places actually worth your time.
- **✍️ Writes like you** — personalized German applications from your own template, tailored to each listing.
- **🔀 Covers three platforms** — ImmoScout24, WG-Gesucht, and immobilie1.de, all from one Gmail inbox.
- **🔒 Private and cheap** — runs on your own machine. Listings and your profile go to the LLM provider you choose (Gemini's free tier is plenty), or stay local with Ollama.
- **🖐️ Keeps you in control** — the recommended mode drafts each application and emails it to you to review and send yourself. Nothing goes out automatically.

## How it works

```mermaid
flowchart LR
    A["📧 Gmail<br/>listing alert"] --> B{"Pre-filter<br/>keywords"}
    B -->|reject| X["🗑️ Skip"]
    B -->|pass| C["🌐 Scrape the<br/>full listing"]
    C --> F2{"Check price · size<br/>area · images"}
    F2 -->|reject| X
    F2 -->|pass| D{"🤖 LLM checks<br/>and scores the fit"}
    D -->|poor match| X
    D -->|good match| E["✍️ Draft a personal<br/>German application"]
    E --> F["📤 Queue for review<br/>or auto-submit"]
    F --> G["✅ Email you the<br/>listing + draft"]
```

The bot runs on your machine in a loop: it polls Gmail every few minutes, and each new listing
flows through the pipeline above on its own. You just read the emails it sends you.

---

## Setup

You'll need **Python 3.10+**, **git**, and a **Gmail account**. Setup is one command.

### 1. Clone and run the wizard

```bash
git clone https://github.com/quzle/immocheck.git
cd immocheck
python setup.py          # if "python" isn't found (macOS, Linux): python3 setup.py
```

`setup.py` creates a virtual environment, installs everything (including the Chromium
browser Playwright needs), and walks you through an interactive wizard that writes your
config — no files to edit by hand. Re-run just the questions anytime with
`python setup.py --config-only`.

**Have these two things ready before you run it:**

| The wizard asks for | Where to get it |
|---|---|
| **Gmail app password** | [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) — requires 2-step verification. This is *not* your normal Gmail password. |
| **Gemini API key** *(free)* | [aistudio.google.com/apikey](https://aistudio.google.com/apikey) → **Create API key**. The free tier is plenty for a personal search. (Prefer Anthropic or a fully local model? The wizard offers both.) |

### 2. Tell it about you

The wizard creates `templates/renter_profile.txt` from a template — **edit it** with your
tenant details (age, job, income, why you're a good tenant). The LLM uses this to score
apartments and write your applications, so it's worth a few minutes. You can also adjust
`templates/application_template.txt` to set the tone of the German message.

> These files are gitignored, so your details never get committed. If they ever go missing,
> ImmoCheck recreates them from the `.example` templates on the next run.

### 3. Set up a Gmail label for your alerts

Create a Gmail label and a filter so listing alert emails land in it — that's the folder
ImmoCheck polls. The exact steps are in [Gmail setup](#gmail-setup) below. (The wizard asks
for the label name; the default is `ImmoScout`.)

### 4. Log in to ImmoScout24 once

ImmoCheck loads listing pages in its **own dedicated Chrome profile**, kept separate from
your everyday browser so both can run at once. Log in once and the session is reused:

```bash
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python test_login.py
```

A browser window opens — log in to ImmoScout24. It saves the session automatically; repeat
only if ImmoScout24 logs you out.

### 5. First run

Safe defaults mean nothing is submitted automatically, so just start it (with the virtual
environment active, as in step 4):

```bash
python main.py
```

It keeps running and checks for new alerts every few minutes. Stop it with `Ctrl+C`.

### 6. Create a shortcut *(optional)*

Start ImmoCheck with a double-click instead of the terminal. Launcher files are gitignored,
so yours stays on your machine.

<details>
<summary><b>macOS</b></summary>

In the project folder, run:

```bash
cat > ImmoCheck.command <<'EOF'
#!/bin/bash
cd "$(dirname "$0")"
.venv/bin/python main.py
EOF
chmod +x ImmoCheck.command
```

Double-click `ImmoCheck.command` in Finder to start. To start it from the Desktop,
right-click the file, choose **Make Alias**, and move the alias there.

</details>

<details>
<summary><b>Windows</b></summary>

1. In the project folder, create a text file named `ImmoCheck.bat` with this content:

   ```bat
   @echo off
   cd /d "%~dp0"
   .venv\Scripts\python.exe main.py
   pause
   ```

2. Right-click it and choose **Send to → Desktop (create shortcut)**. On Windows 11, click
   **Show more options** first.

If Windows saves the file as `ImmoCheck.bat.txt`, turn on **File name extensions** in
Explorer's View menu and rename it.

</details>

<details>
<summary><b>Linux desktop</b></summary>

In the project folder, run:

```bash
mkdir -p ~/.local/share/applications
cat > ~/.local/share/applications/immocheck.desktop <<EOF
[Desktop Entry]
Type=Application
Name=ImmoCheck
Path=$PWD
Exec="$PWD/.venv/bin/python" main.py
Terminal=true
EOF
```

ImmoCheck then appears in your applications menu. If you move the project folder, run this
again. To run it all the time without a desktop, see
[Always-on Linux machine](#always-on-linux-machine).

</details>

To start a [second profile](#multiple-profiles), add its settings file to the launcher:

| System | Change |
|---|---|
| macOS | `DOTENV_FILE=.env.profile2 .venv/bin/python main.py` |
| Windows | Add the line `set DOTENV_FILE=.env.profile2` above the Python line |
| Linux | Put `env DOTENV_FILE=.env.profile2` directly after `Exec=` |

<details>
<summary>Prefer to set things up manually, without the wizard?</summary>

```bash
# 1. Virtual environment
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

# 2. Dependencies
pip install -r requirements.txt
playwright install chromium

# 3. Config — copy the template and edit .env.local by hand
cp .env.example .env.local           # Windows: copy .env.example .env.local
```

Then edit `.env.local` (see `.env.example` for the full, commented list). The essentials:

| Variable | Description |
|---|---|
| `IMAP_EMAIL` | Gmail address that receives listing alerts |
| `IMAP_PASSWORD` | Gmail **app password** — [generate here](https://myaccount.google.com/apppasswords) (needs 2-step verification) |
| `IMAP_FOLDER` | Name of the Gmail label for ImmoScout24 emails |
| `GEMINI_API_KEY` | [Gemini API key](https://aistudio.google.com/apikey) (or set `ANTHROPIC_API_KEY` + `LLM_PROVIDER=anthropic`) |

Optionally set `OFFICE_LOCATION` and `TRANSIT_LINES` for commute-aware scoring. Then create
your profile files from the templates and fill them in:

```bash
cp templates/renter_profile.example.txt templates/renter_profile.txt
cp templates/application_template.example.txt templates/application_template.txt
cp templates/application_template_verbose.example.txt templates/application_template_verbose.txt
cp templates/applicant_form.example.json templates/applicant_form.json   # only for browser auto-submit
```

Finally, log in (`python test_login.py`) and run (`python main.py`).

</details>

---

## Gmail setup

ImmoCheck reads listing alerts from a Gmail label. Do this once, on the Gmail side:

1. Create a Gmail label (e.g. `ImmoScout`) for alert emails.
2. Add a Gmail filter to auto-label incoming alerts from ImmoScout24 (filter by sender: `noreply@immobilienscout24.de`).
3. Generate an app password at [myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) (requires 2-step verification).

That's all you edit here — `setup.py` asks for the app password and the label name, so
have the label created and the app password copied before you run the wizard.

**Additional platforms (optional).** These aren't covered by the wizard. Create a separate
Gmail label per platform, filter its alerts into that label, and set the matching variable
in `.env.local`:

| Platform | Variable | Example label | Filter by sender |
|---|---|---|---|
| WG-Gesucht | `IMAP_WGGESUCHT_FOLDER` | `WG-Gesucht` | `noreply@wg-gesucht.de` |
| immobilie1.de | `IMAP_IMMOBILIE1_FOLDER` | `Immobilie1` | `noreply@immobilie1.de` |

Leave a variable blank to disable that platform. (immobilie1 alerts are sent via Brevo
with click-tracking links; the parser resolves each link to the real listing URL.)

---

## Submission modes

> **Note:** Automatic browser submission is currently unreliable — ImmoScout24's CAPTCHA system generally blocks Playwright automation. The recommended mode is `FORCE_EMAIL_FALLBACK=true`, which queues applications and emails you the listing and drafted message for manual submission.

### Fallback / manual *(recommended)*

This is the **default** — the wizard leaves `FORCE_EMAIL_FALLBACK=true`. Approved applications are written to `outputs/pending_applications.jsonl` and you receive an email notification with the drafted message. Use the dashboard to review and copy them:

```bash
python tools/generate_pending_html.py
```

### Browser automation *(experimental)*

Playwright attempts to fill and submit the contact form automatically. This may work intermittently but is frequently interrupted by CAPTCHA. To try it, set `FORCE_EMAIL_FALLBACK=false` in `.env.local`; keep `PLAYWRIGHT_HEADLESS=false`, because ImmoScout24 blocks headless browsers. This mode uses your contact details from `templates/applicant_form.json`.

---

## Key settings

The wizard sets the common ones for you. To change any setting later, edit `.env.local`
(see `.env.example` for the full, commented list) or re-run `python setup.py --config-only`.

| Variable | Default | Description |
|---|---|---|
| `POLL_INTERVAL` | `300` | Seconds between Gmail checks |
| `MAX_WARMMIETE` | `1500` | Maximum warm rent budget (€) |
| `MIN_IMAGES` | `2` | Minimum images required per listing |
| `EMAIL_MAX_AGE_DAYS` | `14` | Unread alert emails older than this many days are marked as read and never processed (`0` = no limit) |
| `ALLOWED_POSTCODES` | *(empty)* | Comma-separated postcodes; listings elsewhere are rejected (empty = off) |
| `MIN_SIZE_SQM` | `0` | Minimum living area in m² (`0` = off) |
| `MOVE_IN_DATE` | *(empty)* | Ideal move-in date (`YYYY-MM-DD`), for the availability score |
| `MOVE_IN_LEAD_DAYS` | `0` | Alternative to `MOVE_IN_DATE`: ideal move-in, in days from today (`0` = off) |
| `RENTER_PROFILE_FILE` | `templates/renter_profile.txt` | Tenant profile to use, e.g. one per `.env` profile |
| `LLM_PROVIDER` | `gemini` | LLM backend: `anthropic`, `gemini`, or `ollama` |
| `LLM_MODEL` | `gemini-3.1-flash-lite` | Model to use with Gemini or Anthropic (Ollama uses `OLLAMA_MODEL`) |
| `NOTIFICATION_RECIPIENTS` | your `IMAP_EMAIL` | Who gets the notification emails (comma-separated) |
| `NTFY_TOPIC` | *(empty)* | Push notifications via [ntfy.sh](https://ntfy.sh) (empty = off). Choose a name nobody can guess: anyone who knows it can read them |
| `PLAYWRIGHT_HEADLESS` | `false` | Run the browser without a window. ImmoScout24 blocks this |
| `FORCE_EMAIL_FALLBACK` | `true` | Skip browser auto-submission; queue + email every application for manual submission |
| `DRY_RUN` | `true` | Only affects the browser path (`FORCE_EMAIL_FALLBACK=false`): skip the final submit click. Does not disable fallback emails |
| `ENABLE_TRANSLATION` | `false` | Translate drafted applications to English (requires DeepL key) |
| `MOCK_LLM` | `false` | Use mock responses for development (no API calls) |

---

## Project structure

```
setup.py                      One-command setup wizard (venv, deps, config)
.env.example                  Config template (the wizard writes .env.local from it)
main.py                       The bot itself (see Modules below)
test_login.py                 Log in to ImmoScout24 and save the session
linux/                        Always-on service for Debian (install.sh, session.sh)
templates/
  *.example.txt / .json       Templates to copy and fill in (committed)
  renter_profile.txt              Your tenant profile (gitignored; from .example)
  application_template.txt        Your application text (gitignored; from .example)
  application_template_verbose.txt  Longer application variant (gitignored; from .example)
  applicant_form.json             Your contact-form details (gitignored; from .example)
  prompts.json                    LLM evaluation, drafting, and scoring prompts
data/
  processed_listings.json     Deduplication database (created on first run)
  failed_listings.json        Listings waiting for another attempt
outputs/
  logs/                       Session logs (yymmdd-hhmm-immoCheck.log)
  debug_emails/               Raw parsed email HTML
  submitted/                  Saved copies of approved listings (.mhtml)
  pending_applications.jsonl  Queue of approved applications
  actions.jsonl               Structured log of all listing decisions
tools/
  generate_pending_html.py    Dashboard for pending applications
  send_pending_emails.py      Re-send notification emails for queued apps
tests/
  sample_alert.html           Sample alert email for testing
```

---

## Log status tags

| Tag | Meaning |
|---|---|
| `[SKIP_OLD]` | Alert emails past the age limit, marked as read |
| `[QUEUE]` | Task queued |
| `[SKIP]` | Listing already handled |
| `[LOAD]` | Page load started |
| `[EXTRACT]` | Extracting listing details |
| `[EVAL]` | LLM evaluation in progress |
| `[SCORE]` | Scoring the listing |
| `[DRAFT]` | Drafting application |
| `[SUBMIT]` | Submitting application |
| `[APPROVE]` | Application emailed to you, or submitted by the browser |
| `[REJECT_FILTER]` | Rejected by blocked keyword or invalid link |
| `[REJECT_DEACTIVATED]` | Listing is no longer online |
| `[REJECT_IMAGES]` / `[REJECT_PRICE]` | Too few photos / over budget |
| `[REJECT_AREA]` | Rejected by postcode or minimum size |
| `[REJECT_DURATION]` | WG-Gesucht lease of two years or less |
| `[REJECT_LLM]` | Rejected by LLM evaluation |
| `[CAPTCHA]` | Blocked by a CAPTCHA, will retry |
| `[EVAL_RETRY]` / `[DRAFT_RETRY]` / `[PAGE_RETRY]` | LLM or page error, will retry |
| `[RETRY_QUEUE]` | Trying a listing again after a CAPTCHA, page or LLM error |
| `[BROWSER_RESTART]` | The browser was closed or crashed and is being started again |
| `[ERROR]` | Error — see log for details |

Grep logs by tag:
```bash
grep "\[EVAL\]" outputs/logs/*
```

---

## Troubleshooting

**Bot rejected a good listing**  
Check the log reason tag. Edit `templates/prompts.json` if the LLM criteria are too strict, or `templates/renter_profile.txt` if your profile doesn't match the listing.

**Bot never processes listings**  
Verify your credentials — re-run `python setup.py --config-only` to re-enter them, or check `.env.local` directly (`IMAP_EMAIL`, `IMAP_PASSWORD`, API key). Confirm `IMAP_FOLDER` matches the Gmail label name exactly (case-sensitive). Check `outputs/logs/` for errors.

**CAPTCHA when loading a listing**  
ImmoCheck retries once an hour, up to 5 times, then emails you the listing to check yourself. If it happens a lot, make sure `PLAYWRIGHT_HEADLESS=false` and raise `POLL_INTERVAL`.

**CAPTCHA blocking submission**  
Use `FORCE_EMAIL_FALLBACK=true` and submit the drafted application yourself.

**LLM or page errors**  
These listings are retried automatically, with growing waits of up to 4 hours. If the LLM keeps failing, check your API key and your provider's usage limits.

**Availability score is always the same**  
Set `MOVE_IN_DATE` or `MOVE_IN_LEAD_DAYS`; without them the score is neutral.

---

## Advanced usage

### Multiple profiles

macOS / Linux:
```bash
cp .env.local .env.profile2
# edit .env.profile2
DOTENV_FILE=.env.profile2 python main.py
```

Windows (PowerShell):
```powershell
copy .env.local .env.profile2
# edit .env.profile2
$env:DOTENV_FILE=".env.profile2"; python main.py
```

Use `RENTER_PROFILE_FILE` to give each profile its own tenant details. Profiles share one
history, so a listing handled by one is skipped by the others. Don't run them at the same time.

### Always-on Linux machine

An old laptop or tablet with 2 GB of RAM is enough. Install Debian without a desktop
environment, but with the SSH server, then as your normal user (who needs `sudo`):

```bash
sudo apt install git
git clone https://github.com/quzle/immocheck.git && cd immocheck
# now copy your .env.local, templates/*.txt and (to keep your history) data/*.json here,
# or create new ones with: python3 setup.py --config-only
./linux/install.sh               # or: ./linux/install.sh .env.profile2
sudo reboot
```

ImmoCheck then starts on boot and restarts if it stops. The browser opens on the machine's
own screen, because ImmoScout24 blocks headless browsers. The screen turns off after two
minutes, and the machine no longer goes to sleep. Keep `PLAYWRIGHT_HEADLESS=false`.

```bash
journalctl -u immocheck -f       # watch the log
sudo systemctl stop immocheck    # stop (start / restart work too)
git pull && ./linux/install.sh && sudo systemctl restart immocheck   # update; repeat your env file if you gave one
```

Don't run it on two machines at once: they would read the same emails.

### Local LLM with Ollama

```bash
ollama serve && ollama pull qwen3:14b
```
Choose **ollama** as the provider when you run `python setup.py` (or set `LLM_PROVIDER=ollama` in `.env.local`), then `python main.py`. No API key needed.

### Send the queued applications again

Emails you every application in `outputs/pending_applications.jsonl` once more:

```bash
python tools/send_pending_emails.py
```

### Preview the notification email

Send yourself one test notification built from a saved listing snapshot — uses
the real extraction and email code (only the LLM scores/translation are mocked),
so it reflects exactly what production sends:
```bash
python main.py --test-email                          # oldest saved snapshot
python main.py --test-email outputs/submitted/is24_168763633.mhtml   # a specific one
```

---

## Modules

| File | Purpose |
|---|---|
| `main.py` | Entry point and async orchestration loop |
| `config.py` | Configuration loading and validation |
| `email_ingestion.py` | Gmail IMAP polling |
| `email_parser.py` | Parse ImmoScout24 and immobilie1.de alert emails |
| `wg_gesucht_parser.py` | Parse WG-Gesucht alert emails |
| `listing_filters.py` | Keyword pre-filter; postcode, size and lease checks |
| `page_scraper.py` | ImmoScout24 scraper |
| `llm_evaluator.py` | LLM evaluation, scoring and drafting (3 providers) |
| `browser.py` | Browser launch and form submission |
| `application_fallback.py` | Fallback queue and email notification |
| `email_notifications.py` | HTML email construction and delivery |
| `push_notifications.py` | Optional push notifications (ntfy) |
| `state.py` | Processed listings and retries (JSON files) |
| `translation.py` | Optional translation (DeepL) |
| `wg_gesucht_scraper.py` | WG-Gesucht scraper |
| `immobilie1_scraper.py` | immobilie1.de scraper |
| `utils.py` | File helpers |

---

## Disclaimer

ImmoCheck is an independent, personal-use project shared for educational purposes.
It is **not affiliated with, endorsed by, or connected to** ImmoScout24, WG-Gesucht,
immobilie1.de, or any other listing platform. All product names, logos, and trademarks
are the property of their respective owners.

Automating access to these platforms — scraping listing pages, polling for alerts, or
submitting applications programmatically — **may violate their Terms of Service** and
could result in your account being rate-limited, suspended, or banned. Automated access
can also be subject to local laws.

**You use this software entirely at your own risk and are solely responsible** for how
you use it, for complying with each platform's terms and applicable law, and for the
content of any application you submit. Please be considerate: keep polling intervals
reasonable and don't hammer the platforms. The software is provided "as is", without
warranty of any kind, as set out in the [LICENSE](LICENSE).

---

## License

Released under the [MIT License](LICENSE).
