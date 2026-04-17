# 🤖 Web Research & Report Generator Agent

A 100% free AI agent that researches any topic on the web and generates
a structured Markdown report — no paid APIs, no subscriptions.

---

## 🛠️ Tech Stack (All Free)

| Component     | Tool                     | Cost  |
|---------------|--------------------------|-------|
| AI Brain      | Google Gemini Flash API  | Free  |
| Web Search    | DuckDuckGo API           | Free  |
| Language      | Python 3.9+              | Free  |
| Hosting       | Your own computer        | Free  |

---

## ⚡ Setup (5 minutes)

### Step 1 — Get your FREE Gemini API key
1. Go to: https://aistudio.google.com/app/apikey
2. Sign in with your Google account
3. Click **"Create API Key"**
4. Copy the key

### Step 2 — Add your API key
Open `agent.py` and find this line near the top:

```python
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "YOUR_GEMINI_API_KEY_HERE")
```

Replace `YOUR_GEMINI_API_KEY_HERE` with your actual key.

**OR** set it as an environment variable (more secure):
```bash
# Mac/Linux
export GEMINI_API_KEY="your_key_here"

# Windows
set GEMINI_API_KEY=your_key_here
```

### Step 3 — Run the agent
```bash
python agent.py
```

### Step 4 — Enter your topic
```
Enter research topic: Solar energy trends 2025
```

The agent will:
1. 📋 Plan 4 search queries
2. 🌐 Search the web & fetch pages
3. ✍️ Generate a full Markdown report
4. 💾 Save it as a .md file

---

## 📄 Example Output

```markdown
# Solar Energy Trends 2025 — Research Report
*Generated: January 15, 2025*

## Executive Summary
Solar energy has seen rapid growth...

## Key Findings
- Global solar capacity grew 45% in 2024
- Costs dropped to $0.02/kWh in some regions
...
```

---

## 🔧 How the Agent Works

```
User gives topic
      ↓
[PLAN]  Gemini generates 4 search queries
      ↓
[ACT]   DuckDuckGo searches each query
        + fetches web page content
      ↓
[REPORT] Gemini synthesises all info
         into structured report
      ↓
Report saved as .md file
```

---

## 💡 Tips

- Be specific: `"AI in radiology 2025"` is better than `"AI"`
- Reports are saved as `.md` files — open in VS Code or Obsidian
- You can run it multiple times on different topics
- Free Gemini tier allows ~60 requests/minute

---

## 🚀 Next Upgrades (Optional)

- Add email delivery of reports (use `smtplib` — free)
- Schedule daily reports (use `cron` or Windows Task Scheduler)
- Add PDF export (use `reportlab` — free)
- Build a simple web UI (use `streamlit` — free)