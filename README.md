# AI-Powered Job Application Tracker

A Django web app to manage and track job applications from a single
dashboard: add jobs, update status, manage interviews, search/filter,
and analyze job descriptions with AI (Claude).

## Features

- **Auth**: register, login, logout, per-user data isolation
- **Job Applications**: create / list / detail / edit / delete
  - Fields: job title, company, description, location, salary, URL,
    application date, status, category/tags, notes
- **Status pipeline**: Wishlist → Applied → Screening → Interview →
  Selected / Rejected
- **Search & filter**: by job title/company (search box), status,
  location, category/tag
- **Interview management**: date & time, type, meeting link, notes —
  attached to any application
- **Dashboard**: total applications, breakdown by status, recent
  applications, upcoming interviews
- **AI features** (Anthropic Claude API):
  - Job Description Analyzer → summary, required skills, required
    experience, important technologies, interview prep tips
  - (Optional) Resume ↔ Job Match Analysis
  - (Optional) AI-generated interview questions

## Tech stack

- Python / Django 5
- SQLite (default, zero-config)
- Bootstrap 5 (CDN) for styling
- Anthropic API (`anthropic` Python SDK) for the AI features

## Project structure

```
jobtracker/
├── jobtracker/          # Django project settings/urls
├── tracker/             # Main app: models, views, forms, templates
│   ├── models.py        # JobApplication, Interview, AIAnalysis
│   ├── views.py
│   ├── forms.py
│   ├── ai_utils.py       # Anthropic API wrapper
│   └── templates/
├── templates/base.html
├── static/css/style.css
├── requirements.txt
├── .env.example
└── manage.py
```

## Setup

1. **Clone & enter the project**
   ```bash
   git clone <your-repo-url>
   cd jobtracker
   ```

2. **Create a virtual environment & install dependencies**
   ```bash
   python -m venv venv
   source venv/bin/activate      # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Then edit `.env` and set:
   - `DJANGO_SECRET_KEY` — any long random string
   - `ANTHROPIC_API_KEY` — your key from https://console.anthropic.com/
     (required only for the AI features; the rest of the app works
     without it)

4. **Run migrations**
   ```bash
   python manage.py migrate
   ```

5. **Create an admin user (optional, for /admin/)**
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the dev server**
   ```bash
   python manage.py runserver
   ```
   Visit http://127.0.0.1:8000/ — you'll be redirected to login/register.

## Using the AI features

Open any application's detail page and:
- Click **Analyze Job Description** to get a structured summary,
  required skills, experience level, technologies, and interview
  prep tips.
- Paste your resume text and click **Analyze Match** for a match
  score + strengths/gaps.
- Click **Generate Questions** for likely interview questions.

These calls require `ANTHROPIC_API_KEY` to be set in `.env`. If it's
missing, the app shows a friendly error instead of crashing.

## Security notes

- API keys and secrets are read from `.env`, which is git-ignored —
  **never commit `.env`** or hard-code keys in source.
- Each user only sees and edits their own applications
  (`request.user` filtering + `get_object_or_404(..., user=request.user)`).
- CSRF protection is on by default for every form.

## Suggested next steps / extension ideas

- Pagination on the application list
- CSV export of applications
- Email reminders before interviews
- Kanban-style drag-and-drop status board


<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/595051ef-ed56-4c3b-87d0-80347ee19c5e" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/8803f041-0b48-4fae-8dc0-78686a0e5b50" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/6a9ff021-30e8-422d-b575-3ff5976c50b1" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/c6e2b4a9-3f0c-45e0-87e9-957304f03be6" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/0461e41d-3515-4366-bbb9-a527b83e3b0e" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/fea6d5c7-a4f5-415c-9c2b-6702a5ebfe7f" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/2ff60b4e-edb8-4db1-bc6a-6b744ed2cf0e" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/6971fce4-26f5-43bd-8451-c808bfba126e" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/200c1382-956c-43c1-b995-7c726bc47317" />
<img width="1920" height="1040" alt="image" src="https://github.com/user-attachments/assets/092a4c50-b273-4ed6-846b-6c56f76beb62" />




