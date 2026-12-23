# FinnacleDesk

An AI-powered Finance Help Desk that helps employees get instant answers about expense policies and automates expense claim processing using receipt photos.

## 🚀 Live Demo

**Try it now:** [https://web-production-a2eeba92.up.railway.app](https://web-production-a2eeba92.up.railway.app)

## 📋 What It Does

FinnacleDesk eliminates the need for employees to email HR/Finance with policy questions or submit paper receipts. Instead, employees can:

1. **Ask Questions** - Get instant answers from the company handbook with rule citations
2. **Upload Receipts** - Submit expense claims via photo and get automatic approval/rejection
3. **Check Claims** - View status of their expense claims in real-time

## ✨ Key Features

### 🤖 AI-Powered Q&A
- Semantic search using 768-dimension embeddings (Gemini text-embedding-004)
- RAG (Retrieval Augmented Generation) for accurate, grounded answers
- Citation validation to prevent hallucinations
- Confidence scoring (Verified/Partial/Not Covered)

### 📸 Receipt Processing
- OCR reads receipt text from images
- Automatic rule validation (meal limits, deadlines, duplicates)
- Instant approval for valid claims (AUTO-001)
- Manager review for over-limit expenses
- Duplicate detection using normalized vendor+date pairs

### 🔒 Security Features
- **Pre-flight guard** - Blocks unauthorized access before any AI call
- **Data isolation** - Users can only see their own claims
- **Prompt injection resistance** - Decision logic in code, not AI
- **HMAC-signed approval links** - Tamper-proof manager approval URLs

### 🧪 Automated Testing
- 14 evaluation scenarios running in CI/CD
- 0% hallucination rate across test suite
- Replay mode for zero-cost testing (no API calls)
- Cost and latency tracking

## 🛠️ Tech Stack

**Backend:**
- Python 3.12
- FastAPI (async web framework)
- Uvicorn (ASGI server)

**AI/ML:**
- Google Gemini 3.5 Flash-Lite
- ChromaDB (vector database)
- LangGraph (agent workflows)
- MCP (Model Context Protocol)

**Data:**
- SQLite (development database)
- CSV data sources (employees, claims, rule card)

**Deployment:**
- Railway.app (cloud hosting)
- GitHub Actions (CI/CD with automated evals)

## 📖 How to Use

### For Employees:

1. **Select your name** from the dropdown (e.g., Rohan Gupta)

2. **Ask policy questions:**
   - "What is my meal limit?"
   - "How many days do I have to submit an expense claim?"
   - "What is the status of my last claim?"

3. **Submit receipts:**
   - Click the 📎 attachment icon
   - Upload a receipt photo
   - Confirm with "yes"
   - Get instant approval or manager review

### Example Interaction:

```
You: What is my meal limit?
AI: According to FIN-001 (Meals), your meal limit depends on your grade:
    - Grade 1: ₹1,500
    - Grade 2: ₹2,000  
    - Grade 3: ₹2,500
    Your grade is in HR-017.
    
Citations: FIN-001 from Employee Handbook
Confidence: Verified (0.71)
```

## 🏗️ Architecture

```
┌─────────────┐
│  Chat Page  │ (HTML/JS Frontend)
└──────┬──────┘
       │
┌──────▼──────┐
│   FastAPI   │ (REST API Server)
│   main.py   │
└──────┬──────┘
       │
┌──────▼──────┐
│  handler.py │ (Orchestrator)
└──┬─────┬────┘
   │     │
   │     └────► guard.py (Security checks)
   │
┌──▼──────────┐
│  agent.py   │ (LangGraph Agent)
└──┬─────┬────┘
   │     │
   │     ├────► search_handbook (MCP tool)
   │     └────► get_my_expense_claims (MCP tool)
   │
┌──▼──────────┐
│  Gemini API │ (AI Model)
└─────────────┘
```

## 🧪 Testing

The project includes comprehensive automated tests:

```bash
# Run all tests
uv run pytest

# Run module-specific tests
uv run pytest tests/test_module6.py

# Run evaluation suite (replay mode)
MODEL_MODE=replay uv run pytest evals
```

**Test Coverage:**
- 62 unit/integration tests
- 14 end-to-end evaluation scenarios
- 0% hallucination rate
- All security checks validated

## 📊 Performance Metrics

From the evaluation suite (14 test cases):

- **AI Calls:** 16 total
- **Tokens:** 16,752 input + 1,598 output
- **Cost:** ~$0.009 per full test run (at Gemini's list pricing)
- **Latency:** Median 3.73 seconds per request
- **Hallucination Rate:** 0%

## 🔐 Environment Variables

Required for deployment:

```env
GEMINI_API_KEY=your_gemini_api_key
APP_NOW=2026-12-09T14:45:00+05:30
LANGSMITH_TRACING=false
LANGSMITH_PROJECT=finnacledesk
LANGCHAIN_TRACING_V2=false
LANGSMITH_API_KEY=your_langsmith_key
```

## 🚀 Local Development

### Prerequisites
- Python 3.12+
- uv (package manager)
- Gemini API key

### Setup

```bash
# Clone the repository
git clone https://github.com/mundhesrushti7/FinnacleDesk.git
cd FinnacleDesk

# Install dependencies
uv sync

# Set up environment variables
cp .env.example .env
# Edit .env and add your GEMINI_API_KEY

# Build the handbook index
uv run python build_index.py

# Run the server
uv run uvicorn main:app --reload --host 127.0.0.1 --port 8000

# Open in browser
# http://127.0.0.1:8000
```

## 📚 Project Modules

This project was built following the G.U.I.D.E. methodology across 6 modules:

| Module | Topic | What Was Built |
|--------|-------|----------------|
| **Module 1** | AI Chat with Retry Logic | FastAPI server, Gemini integration, exponential backoff |
| **Module 2** | Handbook Search with RAG | ChromaDB embeddings, semantic search, citation validation |
| **Module 3a** | MCP Tools Integration | MCP server, tool exposure, security-by-design |
| **Module 3b** | LangGraph Agent | State machine, function calling, guard pattern, loop limits |
| **Module 4** | Receipt Processing | OCR, rule engine, duplicate detection, pure functions |
| **Module 5** | Manager Approval | HMAC signing, state machine, atomic operations, first-click-wins |
| **Module 6** | Automated Evals in CI | Test scenarios, replay mode, hallucination metrics, CI/CD |

## 🎓 Learning Outcomes

This project demonstrates:

✅ **AI/ML Concepts:**
- RAG (Retrieval Augmented Generation)
- Vector embeddings and semantic search
- Hallucination prevention and validation
- LLM function calling
- Agent workflows with LangGraph

✅ **Software Engineering:**
- API design with FastAPI
- Async programming with asyncio
- State machines for business logic
- Pure functions for testability
- CI/CD with automated testing

✅ **Security:**
- Input validation and sanitization
- Authentication and authorization
- Cryptographic signatures (HMAC)
- Prompt injection resistance
- Data isolation

✅ **Testing:**
- Unit and integration tests
- End-to-end evaluation scenarios
- Cost and latency tracking
- Zero-cost CI testing with replay mode

## ⚠️ Current Limitations

**SQLite Database:**
- Data resets on Railway container restart
- Not suitable for production multi-user scenarios
- Upgrade to PostgreSQL recommended for production

**No Email Service:**
- Manager approval emails not configured
- Would need SMTP service (SendGrid, etc.)

**LangSmith Tracing:**
- Tracing disabled due to API key permissions
- Logs show warnings but don't affect functionality

## 🔮 Future Enhancements

Potential improvements:
- [ ] Migrate to PostgreSQL for data persistence
- [ ] Add email notifications for manager approvals
- [ ] Implement user authentication (OAuth/JWT)
- [ ] Add custom domain and HTTPS
- [ ] Create admin dashboard for policy management
- [ ] Support multiple languages (i18n)
- [ ] Add voice input for accessibility
- [ ] Implement approval workflows with multiple levels
- [ ] Add analytics dashboard (token usage, costs, latency)
- [ ] Support more expense types (travel, equipment, etc.)

## 📄 License

This project was built as part of the G.U.I.D.E. AI-SDP classroom training.

## 👤 Author

**Rushti Mundhe**
- GitHub: [@mundhesrushti7](https://github.com/mundhesrushti7)
- Project: [FinnacleDesk](https://github.com/mundhesrushti7/FinnacleDesk)

## 🙏 Acknowledgments

- Built using the G.U.I.D.E. AI-Software Development Practice methodology
- Powered by Google Gemini 3.5 Flash-Lite
- Deployed on Railway.app

---

**Live Demo:** [https://web-production-a2eeba92.up.railway.app](https://web-production-a2eeba92.up.railway.app)

Built with ❤️ using Python, FastAPI, and AI
