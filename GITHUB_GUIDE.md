# 🚀 GitHub Setup & Push Guide

Complete guide to push your Trizetto Agent project to GitHub.

---

## 📋 Prerequisites

1. **Git installed**
   ```powershell
   # Check if Git is installed
   git --version
   
   # If not installed, download from:
   # https://git-scm.com/download/win
   ```

2. **GitHub account**
   - Sign up at: https://github.com
   - Remember your username and email

3. **GitHub CLI (optional but recommended)**
   ```powershell
   # Install GitHub CLI
   winget install --id GitHub.cli
   
   # Or download from:
   # https://cli.github.com/
   ```

---

## 🎯 Quick Setup (3 Commands)

```powershell
# 1. Initialize Git repository
git init

# 2. Add all files
git add .

# 3. Commit files
git commit -m "Initial commit: LLM-powered hospital scraper"

# 4. Create GitHub repo and push (using GitHub CLI)
gh repo create trizetto-agent --public --source=. --push
```

---

## 📝 Step-by-Step Guide

### Step 1: Configure Git (One-time setup)

```powershell
# Set your name (replace with your actual name)
git config --global user.name "Your Name"

# Set your email (use GitHub email)
git config --global user.email "your.email@example.com"

# Verify configuration
git config --list
```

### Step 2: Create .gitignore File

This tells Git which files to ignore (don't upload).

**Create file:** `.gitignore`

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/

# Virtual Environment
venv/
.venv/
kg_rag/

# Output files
output/
*.json
*.csv
*.xlsx

# ChromaDB
chroma_db/
*.sqlite3

# OS files
.DS_Store
Thumbs.db
desktop.ini

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
*.log

# Environment variables
.env
.env.local

# Temporary files
tmp/
temp/
*.tmp

# Browser data
*.wdm
playwright-state/
```

**Save this in:** `G:\kgisl inovationengineer\trizetto_agent\.gitignore`

### Step 3: Initialize Git Repository

```powershell
# Make sure you're in the project directory
cd "G:\kgisl inovationengineer\trizetto_agent"

# Initialize Git
git init
```

**Expected output:**
```
Initialized empty Git repository in G:/kgisl inovationengineer/trizetto_agent/.git/
```

### Step 4: Add Files to Git

```powershell
# Add all files (respects .gitignore)
git add .

# Check what will be committed
git status
```

**Expected output:**
```
On branch main

Changes to be committed:
  (use "git rm --cached <file>..." to unstage)
        new file:   .gitignore
        new file:   README.md
        new file:   requirements.txt
        new file:   llm_scraper_fully_automated.py
        new file:   simple_agent.py
```

### Step 5: Create First Commit

```powershell
# Commit with descriptive message
git commit -m "Initial commit: LLM-powered hospital scraper with auto-discovery"
```

**Expected output:**
```
[main (root-commit) abc1234] Initial commit: LLM-powered hospital scraper
 5 files changed, 500 insertions(+)
 create mode 100644 .gitignore
 create mode 100644 README.md
 ...
```

### Step 6: Create GitHub Repository

**Method A: Using GitHub CLI (Recommended)**

```powershell
# Login to GitHub
gh auth login

# Follow prompts:
# - Choose: GitHub.com
# - Choose: HTTPS
# - Authenticate: Login via browser

# Create repository and push
gh repo create trizetto-agent --public --source=. --push
```

**Method B: Using GitHub Website**

1. Go to: https://github.com/new
2. Fill in:
   - Repository name: `trizetto-agent`
   - Description: `LLM-powered web scraper for hospital data`
   - Choose: Public or Private
   - **Don't** check "Initialize with README" (we already have files)
3. Click **Create repository**

4. Then in PowerShell:
```powershell
# Add remote repository (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/trizetto-agent.git

# Rename branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

### Step 7: Verify Upload

Visit: `https://github.com/YOUR_USERNAME/trizetto-agent`

You should see all your files!

---

## 📦 Create README.md

Create a file called `README.md` in your project:

```markdown
# Trizetto Agent - LLM-Powered Hospital Scraper

Intelligent web scraper for hospital data using local LLM and vector database.

## Features

- 🤖 **Local LLM** - Runs Llama 3.2 locally via Ollama (no API costs)
- 🗄️ **Vector Database** - ChromaDB for semantic search
- 🌐 **Auto-Discovery** - Automatically finds department pages
- 📊 **Smart Extraction** - LLM-powered data extraction with traditional fallback
- 🔍 **Semantic Search** - Search doctors by natural language

## Installation

### Prerequisites

- Python 3.10+
- Ollama (for local LLM)

### Setup

1. **Clone repository**
   ```bash
   git clone https://github.com/YOUR_USERNAME/trizetto-agent.git
   cd trizetto-agent
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   venv\Scripts\Activate  # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

4. **Install Ollama**
   - Download: https://ollama.com/download
   - Pull model: `ollama pull llama3.2:1b`

## Usage

### Run the scraper

```bash
python llm_scraper_fully_automated.py
```

### Menu Options

1. **Auto-discover and scrape departments**
   - Automatically finds all departments
   - Select by number to scrape
   - Or scrape all at once

2. **Search scraped doctors**
   - Natural language search
   - Semantic matching

3. **View cached departments**
   - See previously discovered departments

## Project Structure

```
trizetto_agent/
├── llm_scraper_fully_automated.py  # Main scraper
├── simple_agent.py                 # Traditional scraper
├── requirements.txt                # Python dependencies
├── .gitignore                      # Git ignore rules
├── output/                         # Scraped data (not in Git)
├── chroma_db/                      # Vector database (not in Git)
└── venv/                           # Virtual environment (not in Git)
```

## Technologies

- **Playwright** - Browser automation
- **Ollama** - Local LLM runtime
- **ChromaDB** - Vector database
- **Python 3.10+** - Core language

## Configuration

Edit these in the code:

```python
scraper = AutomatedLLMScraper(
    model_name="llama3.2:1b",  # Change model here
    base_url="https://www.kghospital.com",  # Change website
    output_dir="./output",
    chroma_dir="./chroma_db"
)
```

## License

MIT License

## Author

Your Name - [GitHub Profile](https://github.com/YOUR_USERNAME)

## Acknowledgments

- Built for Trizetto Facets integration
- Powered by Llama 3.2 via Ollama
```

Save this as `README.md` in your project folder.

---

## 📄 Create requirements.txt

Create `requirements.txt`:

```txt
# Web Scraping
playwright==1.41.0

# LLM & Vector DB
ollama==0.1.6
chromadb==0.4.22

# Utilities
python-dotenv==1.0.0

# Optional (if you add these features)
# pandas==2.1.4
# beautifulsoup4==4.12.2
```

---

## 🔄 Regular Git Workflow

### After making changes:

```powershell
# 1. Check what changed
git status

# 2. Add changed files
git add .

# 3. Commit with message
git commit -m "Add semantic search feature"

# 4. Push to GitHub
git push
```

### Pull latest changes (if working from multiple computers):

```powershell
git pull
```

---

## 🌿 Branching (Advanced)

### Create a feature branch:

```powershell
# Create and switch to new branch
git checkout -b feature/add-database

# Make changes, then commit
git add .
git commit -m "Add database integration"

# Push branch to GitHub
git push -u origin feature/add-database

# Merge to main (on GitHub: create Pull Request)
# Or locally:
git checkout main
git merge feature/add-database
git push
```

---

## 🔐 Using Personal Access Token (PAT)

If Git asks for password:

1. **Generate PAT:**
   - Go to: https://github.com/settings/tokens
   - Click: **Generate new token (classic)**
   - Select scopes: `repo` (all)
   - Copy token (save it somewhere safe!)

2. **Use PAT as password:**
   ```powershell
   git push
   # Username: your_github_username
   # Password: paste_your_PAT_here
   ```

3. **Cache credentials:**
   ```powershell
   git config --global credential.helper store
   # Next time you push, credentials are saved
   ```

---

## 📋 Complete Command Checklist

```powershell
# ✅ Setup (one-time)
git config --global user.name "Your Name"
git config --global user.email "your@email.com"

# ✅ Initialize project
cd "G:\kgisl inovationengineer\trizetto_agent"
git init

# ✅ Create .gitignore (see above)

# ✅ Add and commit
git add .
git commit -m "Initial commit: LLM hospital scraper"

# ✅ Create GitHub repo and push
gh repo create trizetto-agent --public --source=. --push

# OR manually:
git remote add origin https://github.com/YOUR_USERNAME/trizetto-agent.git
git branch -M main
git push -u origin main

# ✅ Future updates
git add .
git commit -m "Description of changes"
git push
```

---

## 🆘 Troubleshooting

### "remote origin already exists"

```powershell
# Remove existing remote
git remote remove origin

# Add new remote
git remote add origin https://github.com/YOUR_USERNAME/trizetto-agent.git
```

### "failed to push some refs"

```powershell
# Pull first, then push
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### "Permission denied"

- Make sure you're logged into GitHub
- Use Personal Access Token as password
- Or use GitHub CLI: `gh auth login`

### Large files error

```powershell
# If files are too large (>100MB)
# Add to .gitignore, then:
git rm --cached path/to/large/file
git commit -m "Remove large file"
git push
```

---

## 🎯 Quick Reference

| Command | Purpose |
|---------|---------|
| `git status` | See what changed |
| `git add .` | Stage all changes |
| `git commit -m "msg"` | Commit changes |
| `git push` | Upload to GitHub |
| `git pull` | Download from GitHub |
| `git log` | View commit history |
| `git diff` | See specific changes |
| `git branch` | List branches |
| `git checkout -b name` | Create new branch |

---

## 🔗 Useful Links

- **GitHub Desktop** (GUI alternative): https://desktop.github.com/
- **Git Documentation**: https://git-scm.com/doc
- **GitHub CLI**: https://cli.github.com/
- **Markdown Guide**: https://guides.github.com/features/mastering-markdown/

---

**You're ready to push to GitHub!** 🚀
