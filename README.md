# APPLUS2-COMPLETO

AI-Powered App Generator - Describe your app idea and get working code.

## Architecture

This application combines three modules:
- **M0 (Discovery)**: Analyzes app descriptions to extract functions and screens
- **M1 (CodeGen)**: Generates backend code with multi-AI consensus
- **M2 (UX/Export)**: Creates design systems and exports to platforms

## Tech Stack

- **Frontend**: React + Vite + TypeScript + Tailwind CSS
- **Backend**: FastAPI + SQLAlchemy + SQLite
- **Auth**: JWT with bcrypt password hashing

## Local Development

### Backend

```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# source venv/bin/activate  # Linux/Mac
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your API keys
uvicorn app.main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit http://localhost:5173

## Environment Variables

### Backend (.env)
```
SECRET_KEY=your-secret-key-generate-with-openssl-rand-hex-32
DATABASE_URL=sqlite+aiosqlite:///./applus2.db
OPENAI_API_KEY=sk-your-openai-key
ANTHROPIC_API_KEY=sk-ant-your-anthropic-key
DEEPSEEK_API_KEY=sk-your-deepseek-key
CORS_ORIGINS=["http://localhost:5173"]
```

### Frontend (.env)
```
VITE_API_URL=http://localhost:8000
```

## Deployment

### Deploy Backend to Railway

1. Create a new project on [Railway](https://railway.app)
2. Connect your GitHub repository
3. Set the root directory to `/backend`
4. Add environment variables:
   - `SECRET_KEY` (generate secure key)
   - `OPENAI_API_KEY`
   - `ANTHROPIC_API_KEY`
   - `DEEPSEEK_API_KEY`
   - `CORS_ORIGINS` (set to your Vercel URL)
5. Railway will auto-detect Python and deploy

Railway Start Command:
```
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

### Deploy Frontend to Vercel

1. Create a new project on [Vercel](https://vercel.com)
2. Connect your GitHub repository
3. Set the root directory to `/frontend`
4. Framework Preset: Vite
5. Add environment variable:
   - `VITE_API_URL` = your Railway backend URL (e.g., https://your-app.railway.app)
6. Deploy

### Post-Deployment

1. Update CORS_ORIGINS in Railway with your Vercel URL
2. Test login/register functionality
3. Create a project and run the pipeline

## API Endpoints

### Auth
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login (returns JWT)
- `GET /api/auth/me` - Get current user

### Projects
- `GET /api/projects` - List user's projects
- `POST /api/projects` - Create project
- `GET /api/projects/{id}` - Get project details
- `DELETE /api/projects/{id}` - Delete project

### Modules
- `POST /api/modules/m0/discovery` - Run M0 Discovery
- `POST /api/modules/m1/codegen` - Run M1 Code Generation
- `POST /api/modules/m2/ux` - Run M2 UX Design
- `POST /api/modules/m2/export` - Run M2 Export

## Pipeline Flow

1. **Create Project**: User describes their app idea
2. **M0 Discovery**: AI extracts functions and screens from description
3. **M1 CodeGen**: Multi-AI system generates backend code with consensus
4. **M2 UX**: Design system and React components are generated
5. **M2 Export**: App is packaged for deployment

## License

MIT
