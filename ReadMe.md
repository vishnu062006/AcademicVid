# AcademicVid 📚🎥

### Turn a textbook chapter into a narrated lesson, in English or Kannada.

**AcademicVid** helps Karnataka school teachers turn a textbook chapter into a ready-to-use lesson:
a narrated video, a presentation with the voice built in, printable study notes, flashcards and a
short quiz. Everything works in **English and Kannada**.

**Live app:** https://academicvid.streamlit.app/

---

## ✨ What a teacher can do

The main page is kept simple on purpose. A teacher picks a chapter, picks a format, and gets the lesson.

**1. Choose the material**

| Source | What it is |
|---|---|
| 📚 **Library** | Ready chapters for Class 9 and 10: Science, Maths and Kannada (KTBS story / poem lessons) |
| 📄 **Upload PDF** | Any textbook chapter PDF (up to 25 MB) |

**2. Choose a format**

| Format | What you get |
|---|---|
| 🎬 **Video** | Slides with a voice that reads each slide out; each slide stays on screen exactly as long as it is being read |
| 📊 **Presentation (PPT)** | One slide per topic, each with its own voice clip. In PowerPoint press **Slide Show (F5)**: every slide reads itself out and moves on by itself. The narration is also given as an MP3 |
| 📝 **Study notes (PDF)** | Clean, printable notes for the whole chapter |
| 🃏 **Flashcards** | Quick recall cards for revision |

**3. Quiz at the end (optional)**
After the lesson the teacher is asked if they want a short board-exam style quiz, with the answer
and an explanation for every question.

**Language:** choose English or ಕನ್ನಡ at the start. Kannada lessons (ಗದ್ಯ / ಪದ್ಯ) automatically
use a story / poem style of explanation (context, meaning, word meanings, key line) instead of the
science-style "concept and example".

**Teacher review (optional):** with the review switch on, the teacher can correct any text the AI wrote before the lesson is made.

---

## 🔐 Team page (`/bmsce`)

`https://academicvid.streamlit.app/bmsce` is a password-protected page for the development team.
It is not linked anywhere on the main page. It has everything the main page has, plus:

* ✍️ **Handwritten notes** — photos of notes are read with Gemini (OCR) and turned into a lesson
* 🧩 **Custom topics** — type a list of topics (for example CSE subjects) and get a lesson that covers them

The password is **not** in the code. It comes from the `ADMIN_PASSWORD` secret (see Setup).
Without it the page stays locked.

---

## ⚙️ How it works

```text
 Chapter PDF / library chapter
        │
        ▼
 Text extraction (pdfplumber + PyMuPDF)
   └─ old-font Kannada KTBS books → page images read with Gemini (OCR)
        │
        ▼
 Gemini → structured lesson (Pydantic schema)
   sections: hook · concept · key equation / key line · example ·
             key points · misconception · narration · quiz
        │
        ▼
 Teacher review (optional edits)
        │
   ┌────┴──────────────┬───────────────────┬──────────────┐
   ▼                   ▼                   ▼              ▼
 Slides (PyMuPDF)    PPT (python-pptx)   Notes PDF      Flashcards
   + one voice clip    + voice clip per    (PyMuPDF)
     per slide           slide, auto-play
     (edge-tts)          and auto-advance
   ▼
 Video: one ffmpeg run, each slide timed to its own voice clip
```

### Fast and light on data

* **Voice:** all clips of a lesson are recorded at the same time (edge-tts, Indian English and
  Kannada voices), and the same sentence is never recorded twice.
* **Video:** made in one ffmpeg run, one frame per slide; a 12-minute lesson is about 4 MB and
  takes a few seconds to encode.
* **Caching:** a chapter's AI lesson, and every finished video / PPT / notes file, is saved on
  disk. Opening the same lesson again is instant and uses no Gemini quota.
* **Notes PDF:** fonts are subset, so the file is about 150 KB.

Voices used: `en-IN-NeerjaNeural` (English) and `kn-IN-SapnaNeural` (Kannada).

---

## 🛠️ Setup

### 1. Clone and install

```bash
git clone https://github.com/vishnu062006/AcademicVid.git
cd AcademicVid
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

The versions in `requirements.txt` are **pinned on purpose**. Streamlit Cloud reinstalls everything
whenever the app wakes up, so an unpinned library can change under the app overnight. To upgrade,
change a version, test locally, then push.

### 2. Secrets

Create a `.env` file in the project folder (it is git-ignored):

```env
GOOGLE_API_KEY=your_gemini_api_key
ADMIN_PASSWORD=choose_a_strong_password
```

On **Streamlit Cloud** put the same two values in *App → Settings → Secrets*:

```toml
GOOGLE_API_KEY = "..."
ADMIN_PASSWORD = "..."
```

### 3. Run

```bash
streamlit run app.py
```

Open http://localhost:8501 (team page: http://localhost:8501/bmsce).

### 4. Check before a demo or a push

```bash
python3 preflight.py
```

It checks the libraries, fonts, ffmpeg, the Gemini key, every library PDF, and that no secrets or junk files are in the repo.

---

## 📚 Adding a library chapter

1. Put the chapter PDF in the project folder.
2. Add it to `manifest.py` under its class and subject.
3. Run `python3 preflight.py`.

Kannada KTBS books use an old (non-Unicode) font, so their pages are read with Gemini the first time
a chapter is opened. **Open each library chapter once before a demo** so it is cached.

---

## 🌙 Keeping the app awake

Streamlit Community Cloud puts an app to sleep after some hours with no visitors. The GitHub Action
`.github/workflows/keep-awake.yml` opens the app in a headless browser every 2 hours, clicks the
wake-up button if needed, and **fails (GitHub emails you) if the app shows an error page**.

It needs one repository variable: *Settings → Secrets and variables → Actions → Variables →*
`APP_URL = https://academicvid.streamlit.app`. Run it by hand from the Actions tab before a demo.

GitHub pauses scheduled workflows after 60 days without a commit; any push turns it back on.

---

## 📁 Project structure

```text
AcademicVid/
├── app.py                  # Main page (teachers): Library + Upload PDF
├── pages/bmsce.py          # Password-protected team page (+ notes OCR, custom topics)
├── strings.py              # All English / Kannada interface text
├── style.css               # Look and feel
├── branding.py             # App name and file-name prefix
├── manifest.py             # Library chapters (class → subject → chapter → PDF)
├── library.py              # Opens library PDFs
├── pdf_parser.py           # Text extraction, old-font Kannada detection
├── ocr.py                  # Gemini OCR for handwritten notes and old-font pages
├── ai_structuring.py       # Gemini prompts (chapter, Kannada story/poem, custom topics)
├── schema.py               # Lesson schema (Pydantic)
├── slides.py               # Slide pictures + what the voice says on each slide
├── tts.py                  # edge-tts voice, parallel and cached
├── video_builder.py        # ffmpeg video assembly
├── ppt_export.py           # PowerPoint with voice per slide
├── transcript_export.py    # Study notes PDF
├── flashcards.py           # Flashcards
├── cache_store.py          # Disk caches for lessons and finished files
├── preflight.py            # Pre-demo / pre-push checks
├── scripts/
│   ├── keep_awake.py       # Used by the keep-awake GitHub Action
│   └── pregenerate_lessons.py
├── assets/fonts/           # Noto Sans Kannada + DejaVu Sans
├── COSTS.md                # Running cost and pay-per-use estimate
└── AUDIT.md                # Audit findings and their status
```

---

## 💰 Costs

Gemini free tier today. On the paid tier a lesson costs roughly ₹1.7 (English) to ₹2.5 (Kannada);
see [COSTS.md](COSTS.md) for the full estimate.

---

## 👨‍💻 Author

Built by **Vishnu Mashalkar** as an AI-powered educational technology project focused on making textbook learning more accessible and engaging.

---

## 📜 License

This project is intended for educational and research purposes.
