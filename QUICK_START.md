# 🚀 Paper IDE - Quick Start Guide

## Test Your Setup Right Now (5 minutes)

### Step 1: Start Backend Server
```bash
# In Terminal 1
cd backend
source venv/bin/activate.fish
uvicorn app.main:app --reload --port 8000
```

**Expected output:**
```
🚀 Paper IDE API starting up...
📊 Database tables created
🤖 AI agents initialized
✅ Ready to serve requests
INFO: Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Test Backend API
```bash
# In Terminal 2 (or new tab)
curl http://localhost:8000/
```

**Expected response:**
```json
{
  "message": "Paper IDE API",
  "version": "1.0.0",
  "features": [
    "Paper analysis and summarization",
    "Dependency tree generation",
    "Interactive Q&A",
    "Code generation",
    "Jupyter notebook integration"
  ]
}
```

### Step 3: View API Documentation
Open in browser: http://localhost:8000/docs

You should see:
- ✅ Interactive API documentation
- ✅ All endpoints listed (papers, dependencies, chat, notebooks)
- ✅ "Try it out" functionality

### Step 4: Start Frontend
```bash
# In Terminal 3
cd frontend
npm run dev
```

**Expected output:**
```
▲ Next.js 15.4.6
- Local: http://localhost:3000

✓ Ready in 1234ms
```

### Step 5: Open Frontend
Visit: http://localhost:3000

You should see:
- ✅ Next.js default page loads
- ✅ No compilation errors
- ✅ Page renders properly

## 🧪 Quick API Tests

### Create a Test Paper
```bash
curl -X POST "http://localhost:8000/api/v1/papers/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Attention Is All You Need",
    "authors": ["Ashish Vaswani", "Noam Shazeer", "Niki Parmar"],
    "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks that include an encoder and a decoder. The best performing models also connect the encoder and decoder through an attention mechanism. We propose a new simple network architecture, the Transformer, based solely on attention mechanisms, dispensing with recurrence and convolutions entirely."
  }'
```

### List Papers
```bash
curl http://localhost:8000/api/v1/papers/
```

### Get Paper Details (use ID from create response)
```bash
curl http://localhost:8000/api/v1/papers/{paper-id-here}
```

### Process Paper with AI
```bash
curl -X POST "http://localhost:8000/api/v1/papers/{paper-id-here}/process"
```

## 🎯 Next Development Steps

### Priority 1: Core Components (2-3 hours)

Create these files in `frontend/src/`:

1. **API Client** (`lib/api.ts`)
```typescript
import axios from 'axios'

export const api = axios.create({
  baseURL: 'http://localhost:8000',
})

export const papersApi = {
  list: () => api.get('/api/v1/papers/'),
  get: (id: string) => api.get(`/api/v1/papers/${id}`),
  create: (data: any) => api.post('/api/v1/papers/', data),
}
```

2. **Paper Card Component** (`components/features/papers/PaperCard.tsx`)
3. **Main Page** (`app/page.tsx`) - Paper list
4. **Paper Detail Page** (`app/paper/[id]/page.tsx`)

### Priority 2: Dependency Visualization (3-4 hours)

1. **Dependency Graph** (`components/features/dependencies/DependencyGraph.tsx`)
2. **D3.js Integration** with interactive nodes
3. **Reading Order Display**

### Priority 3: Polish & Demo (1-2 hours)

1. **Styling and animations**
2. **Error handling**
3. **Loading states**
4. **Mobile responsiveness**

## 🔧 Development Tools

### Useful Commands
```bash
# Backend
cd backend && source venv/bin/activate.fish
python3 test_setup.py          # Test environment
python3 test_server.py         # Test server startup
uvicorn app.main:app --reload  # Start dev server

# Frontend  
cd frontend
npm run dev                    # Start dev server
npm run build                  # Production build
npm run lint                   # Code linting
```

### VS Code Extensions (Recommended)
- ES7+ React/Redux/React-Native snippets
- Tailwind CSS IntelliSense
- TypeScript Importer
- Prettier - Code formatter

## 🐛 Troubleshooting

### Backend Issues
| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: No module named 'app'` | Run from `backend/` directory |
| `spacy model not found` | `python -m spacy download en_core_web_sm` |
| Database errors | Check DATABASE_URL in `.env` |
| OpenAI errors | Verify OPENAI_API_KEY in `.env` |

### Frontend Issues  
| Issue | Solution |
|-------|----------|
| `npm run dev` fails | Delete `node_modules` and run `npm install` |
| TypeScript errors | Check `tsconfig.json` configuration |
| Tailwind not working | Verify `tailwind.config.ts` setup |
| Port 3000 busy | Use `npm run dev -- --port 3001` |

## 📊 Project Structure Overview

```
paper-ide/
├── backend/                    # ✅ Complete & Working
│   ├── app/
│   │   ├── agents/            # AI dependency mapping
│   │   ├── api/               # FastAPI endpoints
│   │   ├── models/            # Database models
│   │   └── services/          # Citation extraction
│   ├── venv/                  # Python environment
│   └── requirements.txt       # Dependencies
├── frontend/                   # 🚧 Structure Ready
│   ├── src/
│   │   ├── app/               # Next.js pages (need content)
│   │   ├── components/        # React components (need to build)
│   │   ├── lib/               # API clients (need to create)
│   │   └── hooks/             # Custom hooks (need to create)
│   ├── package.json           # ✅ All dependencies installed
│   └── tailwind.config.ts     # ✅ Configured
├── openapi.json               # ✅ API specification
└── docker-compose.yml         # ✅ Full stack setup
```

## 🎉 Success Indicators

**You're ready for demo when:**
- [ ] Backend responds at http://localhost:8000/docs
- [ ] Frontend loads at http://localhost:3000  
- [ ] Can create papers via API
- [ ] Paper list displays in frontend
- [ ] Can click on paper to view details
- [ ] Dependency tree visualizes (even with mock data)
- [ ] No console errors in browser

## 🚀 Demo Script (When Ready)

1. **"Let me show you Paper IDE - an AI research assistant"**
2. **Open http://localhost:3000** - "This is the main interface"
3. **Create a paper** - "I'll upload the Transformer paper"
4. **Show AI processing** - "Watch as it extracts insights"
5. **Display dependency tree** - "Here's the innovation - it maps prerequisites"
6. **Navigate relationships** - "Click any node to explore dependencies"
7. **Explain reading order** - "It tells you what to read first"

---

**Your Paper IDE is ready for the final sprint! 🏁**

**Estimated time to working demo: 6-8 hours of focused development.**
