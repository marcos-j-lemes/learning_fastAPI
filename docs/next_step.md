# Complete Guide: Deploying FastAPI to Production

## 📚 Table of Contents
1. The Deployment Process (The Big Picture)
2. Step 1: Environment Variables (Security)
3. Step 2: Production Server (Gunicorn)
4. Step 3: Dockerizing the App
5. Step 4: Where to Deploy (Cloud Platforms)
6. Step 5: DNS and HTTPS

---

## 1. The Deployment Process (The Big Picture)

You are absolutely right to ask this. **Docker is just ONE step.** Here is the complete journey from your laptop to the internet:

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                     THE DEPLOYMENT JOURNEY                                  │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  YOUR LAPTOP                         THE INTERNET                           │
│                                                                             │
│  1. Clean Code                        6. Cloud Platform                     │
│     ├── Structured folders               ├── Render / Railway               │
│     ├── No hardcoded secrets             ├── AWS / DigitalOcean             │
│     └── Requirements.txt                 └── Fly.io                         │
│           │                              │                                  │
│           ▼                              ▼                                  │
│  2. Environment Variables             7. Running Container                  │
│     └── .env file (passwords)            ├── Gunicorn + Uvicorn workers      │
│           │                              └── Port 8000 exposed              │
│           ▼                              │                                  │
│  3. Production Server                 8. Domain & HTTPS                     │
│     └── Gunicorn (not uvicorn alone)       ├── yourdomain.com               │
│           │                                 └── SSL Certificate (Lock 🔒)    │
│           ▼                                                                 │
│  4. Docker                                                               │
│     ├── Dockerfile (instructions)                                         │
│     └── .dockerignore (what to exclude)                                   │
│           │                                                               │
│           ▼                                                               │
│  5. Docker Image                                                          │
│     └── A "snapshot" of your app that runs anywhere                       │
│                                                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Step 1: Environment Variables (Security)

**Rule #1 of Deployment:** NEVER hardcode passwords, API keys, or database URLs in your code.

### Install python-dotenv
```bash
pip install python-dotenv
```

### Create `.env` file (in project root, NEVER commit this to GitHub!)
```env
# .env
APP_NAME=My Production API
DEBUG=False
SECRET_KEY=super_secret_password_here_change_me
DATABASE_URL=postgresql://user:pass@host:5432/dbname
CORS_ORIGINS=["https://myfrontend.com"]
```

### Create `.env.example` (DO commit this - it shows others what variables are needed)
```env
# .env.example
APP_NAME=Your App Name
DEBUG=False
SECRET_KEY=your_secret_key
DATABASE_URL=your_database_url
CORS_ORIGINS=["https://yourdomain.com"]
```

### Update `app/config.py` to read from environment
```python
# app/config.py
import os
from dotenv import load_dotenv

# Load .env file when developing locally
load_dotenv()

class Settings:
    # Read from environment variables, with fallback defaults
    APP_NAME: str = os.getenv("APP_NAME", "My Structured API")
    APP_VERSION: str = "1.0.0"
    
    # In production, DEBUG must be False
    DEBUG: bool = os.getenv("DEBUG", "True").lower() == "true"
    
    SECRET_KEY: str = os.getenv("SECRET_KEY", "default_unsafe_key")
    
    # In production, ONLY allow your real frontend URL
    CORS_ORIGINS: list = os.getenv("CORS_ORIGINS", '["*"]').replace("'", '"')
    
    API_PREFIX: str = "/api/v1"

settings = Settings()
```

---

## 3. Step 2: Production Server (Gunicorn)

In development, you used `uvicorn app.main:app --reload`.
**In production, you CANNOT use `--reload`.** It is slow and consumes too much memory.

We use **Gunicorn** as the process manager, and **Uvicorn** as the worker.

### Update `requirements.txt`
```
fastapi==0.109.0
uvicorn==0.27.0
gunicorn==21.2.0
pydantic[email]==2.5.3
python-dotenv==1.0.0
```

### How Gunicorn works:
```
┌────────────────────────────────────────┐
│           GUNICORN (Manager)           │
│  Listens for traffic on Port 8000      │
├────────────────────────────────────────┤
│                                        │
│  ┌──────────────┐  ┌──────────────┐   │
│  │  Uvicorn     │  │  Uvicorn     │   │
│  │  Worker 1    │  │  Worker 2    │   │
│  │  (handles    │  │  (handles    │   │
│  │   requests)  │  │   requests)  │   │
│  └──────────────┘  └──────────────┘   │
│                                        │
└────────────────────────────────────────┘
```

---

## 4. Step 3: Dockerizing the App

Docker takes your code + Python + dependencies and packages them into a single "image" that runs exactly the same on any computer.

### Create `Dockerfile` (in project root)
```dockerfile
# 1. Use official Python lightweight image
FROM python:3.11-slim

# 2. Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# 3. Set working directory inside the container
WORKDIR /app

# 4. Install dependencies FIRST (Docker caches this step)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copy application code
COPY app/ ./app/
COPY static/ ./static/

# 6. Expose the port the app runs on
EXPOSE 8000

# 7. Command to run in production
# -w 2 = 2 workers (good for small apps)
# -k uvicorn.workers.UvicornWorker = Use Uvicorn inside Gunicorn
CMD ["gunicorn", "app.main:app", "-w", "2", "-k", "uvicorn.workers.UvicornWorker", "-b", "0.0.0.0:8000"]
```

### Create `.dockerignore` (in project root)
**Very important!** Prevents copying junk into your Docker image.
```text
# Folders
venv/
__pycache__/
.git/
.env
tests/

# Files
*.pyc
*.pyo
*.md
model.joblib
```

### Test Docker Locally
```bash
# Build the Docker image
docker build -t my-fastapi-app .

# Run the container
docker run -d -p 8000:8000 --name my-api my-fastapi-app

# Test it
curl http://localhost:8000/api/v1/health

# Stop container when done
docker stop my-api
docker rm my-api
```

---

## 5. Step 4: Where to Deploy (Cloud Platforms)

You have Docker image. Now where do you put it?

### Option A: Easiest (PaaS - Platform as a Service)
*These platforms detect your Dockerfile and deploy automatically.*

| Platform | Free Tier? | Difficulty | Best For |
|----------|-----------|------------|----------|
| **Render** | Yes | ⭐ Easy | Beginners, GitHub integration |
| **Railway** | Yes (limited) | ⭐ Easy | Quick deployments |
| **Fly.io** | Yes | ⭐⭐ Medium | Docker experts, global deployment |

**How to deploy to Render (Example):**
1. Push your code (including Dockerfile) to GitHub.
2. Go to [render.com](https://render.com) and sign up with GitHub.
3. Click "New" -> "Web Service".
4. Connect your GitHub repository.
5. Render automatically finds your `Dockerfile` and builds it!
6. Click "Create Web Service". Done!

### Option B: Traditional (VPS - Virtual Private Server)
*You rent a blank computer and do everything yourself.*

| Platform | Cost | Difficulty |
|----------|------|------------|
| **DigitalOcean Droplets** | $4-6/month | ⭐⭐⭐ Harder |
| **AWS EC2** | Free tier (1 year) | ⭐⭐⭐⭐ Hardest |
| **Linode/Akamai** | $5/month | ⭐⭐⭐ Harder |

**How to deploy to DigitalOcean (Example):**
```bash
# 1. Buy a Droplet (Ubuntu) on DigitalOcean website
# 2. SSH into your server
ssh root@your_server_ip

# 3. Install Docker on the server
curl -fsSL https://get.docker.com -o get-docker.sh
sh get-docker.sh

# 4. Copy your project files to the server (using git)
git clone https://github.com/yourusername/yourproject.git
cd yourproject

# 5. Build and run
docker build -t my-api .
docker run -d -p 80:8000 --env-file .env --name my-api my-api

# Now your API is live at http://your_server_ip!
```

---

## 6. Step 5: DNS and HTTPS (The Final Polish)

When you deploy, you get an IP address (like `157.230.123.45`). You want a name (like `api.yourname.com`) and a secure lock (HTTPS).

### The Process:
```
1. Buy Domain (Namecheap, Cloudflare, GoDaddy) -> $10/year
                          │
2. Add "A Record" in DNS  │
   Point api.yourname.com │
   to 157.230.123.45      │
                          ▼
3. Get Free SSL Certificate (HTTPS 🔒)
   -> Use Cloudflare (Easiest - automatic)
   -> Use Let's Encrypt / Certbot (Free, manual)
```

### Easiest HTTPS: Cloudflare
1. Buy domain on Namecheap.
2. Change "Nameservers" to Cloudflare's nameservers.
3. In Cloudflare dashboard, add DNS record:
   - Type: `A`
   - Name: `api`
   - IPv4: `your_server_ip`
4. Turn ON the "Proxy" orange cloud.
5. **Done!** Cloudforce automatically gives you HTTPS.

---

## 7. Updated Project Structure (Production Ready)

```
my_project/
│
├── app/                          # Application code
│   ├── __init__.py
│   ├── main.py
│   ├── config.py                 # Reads from .env
│   ├── routers/
│   ├── schemas/
│   └── services/
│
├── static/                       # Frontend files
│   ├── index.html
│   ├── css/
│   └── js/
│
├── tests/
│
├── .env                          # ⚠️ SECRETS (Never commit to GitHub!)
├── .env.example                  # ✅ Template for others (Commit this)
├── .gitignore                    # Tells Git to ignore .env, venv, etc.
├── .dockerignore                 # Tells Docker what NOT to copy
├── Dockerfile                    # ⭐ Docker instructions
├── requirements.txt              # Python packages
└── README.md                     # Documentation
```

### Create `.gitignore`
```text
# Environment variables
.env

# Python
venv/
__pycache__/
*.pyc

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# ML Models (usually too big for Git)
*.joblib
*.pkl
```

---

## 🚀 Summary: Your Deployment Checklist

- [ ] 1. Move secrets to `.env` file
- [ ] 2. Update `config.py` to use `os.getenv()`
- [ ] 3. Add `gunicorn` to `requirements.txt`
- [ ] 4. Create `Dockerfile`
- [ ] 5. Create `.dockerignore`
- [ ] 6. Create `.gitignore`
- [ ] 7. Push code to GitHub
- [ ] 8. Deploy to Render/Railway (Easiest) OR DigitalOcean (Harder)
- [ ] 9. Connect custom domain (Optional)
- [ ] 10. Enable HTTPS via Cloudflare (Optional but recommended)

---

**What's next?** 
Now you know how to build, structure, and deploy. When you are ready to come back to **Machine Learning**, we will learn how to put heavy ML models (like PyTorch/Scikit-Learn) inside Docker and deploy them without crashing the server! 

Do you want to try deploying to a specific platform like Render, or do you want to go back to learning Machine Learning integration?
