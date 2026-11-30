# VoiceProof

Voice-first work agreements for informal workers (electricians, plumbers, painters, tailors, mechanics).
The worker speaks the deal in Tamil, Hindi, English or a mix. VoiceProof turns it into a record
(customer, work, amount, advance, pending, deadline), reads it back, and sends the customer a link to confirm.
Later the worker can ask by voice: "How much does Ravi owe me?"

## Run it (one command, no keys)

```bash
docker compose up --build
```

Open http://localhost:3000. No `.env` file and no API keys are needed.

Without Docker:
```bash
cd voiceproof
pip install -r requirements.txt
uvicorn app.main:app --port 3000
```

## Try it in 30 seconds

1. Open http://localhost:3000 in **Chrome or Edge** (required for native browser voice input).
2. On the **Record** tab, click a sample chip (e.g. *Tamil + English*, *Hindi + English*, *English*, or *Number words*) or tap the microphone to speak your agreement.
3. Try **Missing details** to see how the app automatically asks for missing advance amounts or deadlines one question at a time.
4. Click **Yes, save**, then open the customer link to test customer confirmation and dispute workflows.
5. In the **Jobs** tab, view all active agreements, track total pending balance, and record partial payments.
6. In the **Ask** tab, type or ask by voice: *"How much does Ravi owe me?"* or *"Ravi paid 1000"*.
7. In the **Settings** tab, customize your worker/business name or click **Load demo data** to populate sample jobs.

For real voice use Chrome or Edge on http://localhost:3000 (the microphone needs localhost or https).
Voice input uses the browser's built-in speech recognition, so it needs no key. It sends audio to the
browser vendor's speech service, so it needs an internet connection.

## How it handles noise, accents and mixed languages

- A rule-based parser reads Tamil, Hindi and English (Latin or native script), spoken number words
  ("naalu aayiram anju nooru", "saadhe chaar hazaar", "dedh hazaar"), `4.5k`, ₹ and Indian digit grouping.
- Pending is always **calculated** (amount minus advance and payments), never guessed.
- Everything is read back and confirmed before saving. Impossible numbers (advance above total, tiny or huge amounts) raise a warning.
- Missing fields are asked one at a time. After two failed answers the app falls back to typing.
- Every field is editable by tap, so a misheard word never blocks the worker.

## Optional AI mode

Set `ANTHROPIC_API_KEY` or `OPENAI_API_KEY` (see `.env.example`) and the LLM also reads the worker's first
sentence, which helps with unusual phrasing. If the key is missing or the provider fails, the rule-based
parser takes over automatically, so the product never stops working.

## What depends on what

| Part | Needs | If it fails |
|---|---|---|
| Voice input | Browser speech recognition | Type, or use sample chips |
| Voice replies | Browser speech synthesis | Text on screen, "Hear it again" |
| Understanding | Rule-based parser (always) + optional LLM | Rule-based parser |
| Storage | JSON file in a Docker volume | In-memory fallback |

## Layout

```
app/parser.py    rule-based multilingual extraction
app/lexicon.py   Tamil / Hindi / English word lists
app/service.py   draft building, clarifying questions, payment queries
app/llm.py       optional LLM upgrade with fallback
app/store.py     JSON store
app/main.py      FastAPI routes
app/static/      front end (worker app and customer confirmation page)
tests/           32 tests: pytest
```

## Known limits (prototype)

- Tamil and Hindi spoken replies and labels are first drafts and need review by native speakers.
- Records are linked to a browser (no login). Anyone with a customer link can answer that one agreement.
- Browser speech recognition quality varies by accent and noise. Production would add a dedicated speech provider.
