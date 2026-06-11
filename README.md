# Placement Assistant

A full-stack web app for placement preparation. Upload your resume once, then
submit job descriptions (JDs). For each JD you get an ATS score with skill
matching, a personalized learning roadmap, AI interview practice with answer
rating, and a chatbot grounded in your resume + that JD.

> Subscriptions/payments are intentionally not included yet. The quota
> middleware (`backend/src/middlewares/quota.middleware.js`) is already in
> place so free/premium limits can be added later without touching routes.

## Tech Stack

| Part | Tech |
|------|------|
| Frontend | HTML, CSS, vanilla JavaScript (served by Express from `backend/public`) |
| Main API | Node.js + Express (auth, users, resume, histories, chat orchestration) |
| AI Service | Python FastAPI, internal only (ATS scoring, roadmap, interview Q&A, RAG chat) |
| Database | MongoDB Atlas (mongoose) |
| Email | Nodemailer + SMTP (password reset) |
| AI Provider | Google Gemini (API key needed) |

## Project Structure

```
backend/          Express API (chai-backend style src layout)
  src/
    controllers/  route logic
    models/       mongoose schemas
    routes/       route definitions
    middlewares/  auth, multer, quota, error handler
    utils/        ApiError, ApiResponse, asyncHandler, AI client, email
    db/           MongoDB connection
  public/         the frontend (HTML/CSS/JS)
ai-service/       FastAPI service (internal only)
  app/
    routers/      /analyze, /roadmap, /interview/*, /chat
```

## Setup

### 1. MongoDB

Create a free MongoDB Atlas cluster and copy the connection string
(without a database name at the end, e.g. `mongodb+srv://user:pass@cluster.xxxxx.mongodb.net`).

### 2. AI Service (FastAPI)

```bash
cd ai-service
python -m venv venv
# Windows: venv\Scripts\activate   |   Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # then fill in the values
```

Fill `ai-service/.env`:
- `GEMINI_API_KEY` - from https://aistudio.google.com/apikey
- `INTERNAL_API_KEY` - any long random string (must match the backend)

Run it (internal only, never expose this port):

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

### 3. Backend (Express)

```bash
cd backend
npm install
cp .env.example .env   # then fill in the values
npm run dev
```

Fill `backend/.env`:
- `MONGO_URI` - your Atlas connection string
- `JWT_ACCESS_SECRET` / `JWT_REFRESH_SECRET` - two different long random strings
- `INTERNAL_API_KEY` - same value as in `ai-service/.env`
- `SMTP_*` - your SMTP credentials (for Gmail use an App Password)

### 4. Open the app

Go to http://localhost:8080 - the Express server also serves the frontend.

## How a JD analysis works

1. User submits a JD with a name -> Express checks auth, saves the history with
   `status: "analyzing"` and responds immediately
2. Express calls FastAPI in the background (fire-and-forget, no blocking)
3. FastAPI asks Gemini for the ATS score + skills and returns the result
4. Express updates the history to `done` (or `failed`)
5. The frontend polls the history and renders results when ready

## Security notes

- Access token (15 min) lives only in frontend memory, never localStorage
- Refresh token (7 days) is an httpOnly cookie with rotation - reusing an old
  refresh token logs the user out everywhere (theft detection)
- FastAPI binds to 127.0.0.1 and rejects any request without the correct
  `x-internal-key` header, so only the Express backend can reach it
- All secrets live in `.env` files which are gitignored - `.env.example`
  files list what is needed
