# Automated Cold-Outreach Pipeline

> One seed domain in → four API stages → personalized emails out.  
> Zero manual steps after the initial input.

```
python main.py stripe.com
```

---

## How It Works

```
company.domain
     │
     ▼
┌─────────────┐
│  1. Ocean   │  Find lookalike companies (similar firmographics)
│    .io      │  seed domain → list of company domains
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  2. Prospeo │  Find C-suite / VP decision-makers
│             │  domains → contacts + LinkedIn URLs
└──────┬──────┘
       │
       ▼
┌─────────────┐
│ 3. Eazyreach│  Resolve LinkedIn → verified work email
│             │  LinkedIn URLs → real email addresses
└──────┬──────┘
       │
       ▼
  ⚡ CHECKPOINT — Review contacts before emails fire
       │
       ▼
┌─────────────┐
│  4. Brevo   │  Send personalized outreach emails
│             │  emails → sent with custom copy per contact
└─────────────┘
```

---

## Prerequisites

- Python 3.10+
- A custom domain (e.g. `yourdomain.com`) with a company email set up
- API keys for: **Ocean.io**, **Prospeo**, **Eazyreach**, **Brevo**

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/outreach-pipeline.git
cd outreach-pipeline
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure environment
```bash
cp .env.example .env
```

Open `.env` and fill in your API keys:

```env
OCEAN_API_KEY=...
PROSPEO_API_KEY=...
EAZYREACH_API_KEY=...
BREVO_API_KEY=...

SENDER_NAME=Your Name
SENDER_EMAIL=you@yourdomain.com
```

### 4. Run it
```bash
python main.py stripe.com
```

---

## Project Structure

```
outreach-pipeline/
├── main.py                  # CLI entrypoint — orchestrates all 4 stages
├── config.py                # Loads & validates environment variables
├── requirements.txt
├── .env.example             # Template — copy to .env
│
├── stages/
│   ├── ocean.py             # Stage 1: Lookalike companies via Ocean.io
│   ├── prospeo.py           # Stage 2: Decision-makers via Prospeo
│   ├── eazyreach.py         # Stage 3: Email resolution via Eazyreach
│   └── brevo.py             # Stage 4: Send emails via Brevo
│
└── utils/
    ├── logger.py            # Colored terminal output
    └── checkpoint.py        # Safety review before emails fire
```

---

## Configuration Options

| Variable | Default | Description |
|---|---|---|
| `MAX_LOOKALIKES` | `10` | How many lookalike companies to fetch |
| `MAX_CONTACTS_PER_COMPANY` | `3` | Max decision-makers per company |
| `RATE_LIMIT_DELAY` | `1.5` | Seconds between API calls |

---

## Safety Checkpoint

Before any email is sent, the pipeline prints a full table of recipients and asks for explicit confirmation:

```
⚡ SAFETY CHECKPOINT ⚡

  #    Name                   Title                Email                          Company
  ──── ────────────────────── ──────────────────── ────────────────────────────── ────────────────────
  1    Jane Smith             VP of Marketing      jane@acme.com                  Acme Corp
  2    John Doe               Chief Revenue Officer john@globex.com               Globex

  2 email(s) will be sent. This cannot be undone.

  Type  YES  to send, or  NO  to abort:
```

---

## Error Handling

Each stage handles errors independently:
- **401/403**: Invalid API key — exits with a helpful message
- **429**: Rate limited — sleeps and retries or skips gracefully
- **Network errors**: Logged and skipped per contact, pipeline continues
- **Missing data**: Contacts without LinkedIn URLs or resolved emails are skipped

---

## Email Copy

The outreach email template lives in `stages/brevo.py` — edit `EMAIL_BODY_HTML` and `EMAIL_SUBJECT` to customize your pitch.

Available personalization tokens:
- `{first_name}` — contact's first name
- `{title}` — their job title  
- `{company}` — company name / domain
- `{sender_name}` and `{sender_email}` — from your `.env`

---

## API Docs

- [Ocean.io API](https://docs.ocean.io/)
- [Prospeo API](https://app.prospeo.io/api-info)
- [Eazyreach](https://eazyreach.app)
- [Brevo (Sendinblue) API](https://developers.brevo.com/)
# outreach-pipeline
