# KP RAG Dashboard - Modern Full-Stack Implementation

A production-ready modern web application for Kaiser Permanente's RAG (Retrieval-Augmented Generation) knowledge base dashboard.

## 🚀 **Architecture Overview**

### **Frontend (ui2/)**
- **Next.js 14** with React and TypeScript
- **Tailwind CSS** with custom KP brand colors
- **Framer Motion** for smooth animations
- **Shadcn/ui** design system (future integration)
- **Zustand** for state management (planned)

### **Backend (backend/)**
- **FastAPI** with async Python
- **PostgreSQL** for structured data storage
- **Pipeline wrappers** around existing RAG functions
- **Background task processing** for query analysis
- **RESTful API** with comprehensive error handling

## 🏗 **Project Structure**

```
KP_RAG_Model_UI/
├── ui/                         # ✅ Original Streamlit (preserved)
├── ui2/                        # 🆕 Modern Next.js App
│   ├── src/app/               # Next.js 14 app router
│   ├── src/components/        # React components
│   ├── src/lib/              # API client & utilities
│   └── src/types/            # TypeScript definitions
├── backend/                   # 🆕 FastAPI Backend
│   ├── app/api/              # API endpoints
│   ├── app/models/           # Database models & schemas
│   ├── app/core/             # Core configuration
│   └── app/api/pipelines/    # RAG pipeline wrappers
└── KP_RAG/                   # ✅ Existing RAG Logic (preserved)
```

## 🎯 **Key Features**

### **✅ Implemented**
- **Real-time Chat Interface** with session management
- **Integrated Tab System** (Chat, History, Batch, Diagnostics, Analytics)
- **Query Analysis & Storage** with comprehensive metrics matching CSV schema
- **Modern UI/UX** with KP brand colors and smooth animations
- **Production-ready Backend** with async processing and error handling
- **Pipeline Architecture** that preserves existing RAG functionality

### **🔄 In Development** 
- Batch processing implementation
- Article diagnostics with test case generation
- Enhanced analytics with charts (Recharts)
- Advanced filtering and export functionality

## 🚦 **Getting Started**

### **Prerequisites**
- Node.js 18+ 
- Python 3.9+
- PostgreSQL 14+
- Redis (for background tasks)
- OpenAI API key
- Pinecone API key

### **1. Backend Setup**

```bash
# Navigate to backend
cd backend

# Install Python dependencies
pip install -r requirements.txt

# Set up environment variables
cp .env.example .env
# Edit .env with your API keys and database credentials

# Run database migrations (if using Alembic)
alembic upgrade head

# Start the backend
python -m app.main
# API will be available at http://localhost:8000
```

### **2. Frontend Setup**

```bash
# Navigate to frontend
cd ui2

# Install dependencies
npm install

# Set up environment variables
echo "NEXT_PUBLIC_API_URL=http://localhost:8000" > .env.local

# Start development server
npm run dev
# App will be available at http://localhost:3000
```

### **3. Access the Application**

1. **Homepage**: http://localhost:3000
2. **Chat Interface**: http://localhost:3000/chat
3. **API Documentation**: http://localhost:8000/docs (development only)

## 🔧 **Configuration**

### **Backend Environment Variables**
```env
# Database
DATABASE_URL=postgresql://user:password@localhost/kp_rag_dashboard

# RAG APIs
OPENAI_API_KEY=your_openai_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=your_index_name

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

### **Frontend Environment Variables**
```env
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## 📊 **Database Schema**

The application uses two main database tables:

### **query_analysis_results**
Stores comprehensive query analysis matching the existing CSV schema:
- `query_id`, `user_query`, `top_score`, `avg_score`
- `top_match_article_id`, `top_match_segment_type`
- `retrieved_segments`, `retrieved_article_ids`
- `matched_score_threshold`, `answer_provided`
- `llm_answer`, `query_quality`, `query_diagnosis`
- `answer_score`, `answer_label`, `kb_recommendation`

### **chat_sessions & chat_messages**  
Manages chat conversations and associates them with analysis results:
- Session management with message history
- Links messages to query analysis for comprehensive tracking

## 🎨 **Design System**

### **Brand Colors**
- **Primary**: `#0D1B3D` (Navy blue) - Headers, titles, accents
- **Secondary**: `#4A90E2` (Sky blue) - Highlights, cards, charts  
- **Accent**: `#FFD700` (Yellow) - Status chips, call-to-action
- **Background**: `#FFFFFF` (Off-white) - Main surface
- **Light Gray**: `#F7F9FC` - Section dividers, neutral surfaces

### **Typography Hierarchy**
- **H1**: `text-3xl font-semibold` - Page titles
- **H2**: `text-2xl font-medium` - Section headers
- **H3**: `text-xl font-medium` - Subsection headers
- **Body**: `text-base` - Main content
- **Caption**: `text-sm` - Secondary text
- **Meta**: `text-xs` - Timestamps, metadata

## 🔌 **API Endpoints**

### **Chat**
- `POST /api/v1/chat/query` - Send chat query
- `GET /api/v1/chat/sessions` - List chat sessions
- `POST /api/v1/chat/sessions` - Create new session

### **Analysis**  
- `GET /api/v1/analysis/queries` - Get paginated query results with filtering
- `GET /api/v1/analysis/export` - Export results as CSV

### **Batch Processing**
- `POST /api/v1/batch/upload` - Upload CSV for batch processing
- `GET /api/v1/batch/jobs` - List batch jobs

### **Articles & Diagnostics**
- `GET /api/v1/articles` - List articles
- `POST /api/v1/diagnostics/articles/{id}/generate-tests` - Generate test cases

## 🧪 **Development Workflow**

### **Adding New Features**
1. **Backend**: Add API endpoint in `backend/app/api/v1/`
2. **Database**: Add models in `backend/app/models/database.py`
3. **Frontend**: Add component in `ui2/src/components/`
4. **API Client**: Add method in `ui2/src/lib/api.ts`
5. **Types**: Update `ui2/src/types/index.ts`

### **Code Style**
- **Backend**: Follow FastAPI best practices with async/await
- **Frontend**: Use functional components with TypeScript
- **Database**: Use SQLAlchemy ORM with async sessions
- **Styling**: Tailwind CSS with custom utility classes

## 🚀 **Deployment**

### **Frontend (Vercel)**
```bash
npm run build
# Deploy build/ folder to Vercel
```

### **Backend (Railway)**  
```bash
# Use Dockerfile or direct Python deployment
# Set environment variables in Railway dashboard
```

### **Database**
- Use Railway PostgreSQL or dedicated PostgreSQL instance
- Run migrations: `alembic upgrade head`

## 🔍 **Monitoring & Debugging**

### **Backend Logs**
- FastAPI automatic logging to console
- Error tracking with structured logging
- Health check endpoint: `/health`

### **Frontend Debugging**
- React DevTools for component debugging
- Network tab for API call inspection
- Console logs for state changes

## 🤝 **Contributing**

1. **Branch naming**: `feature/your-feature-name`
2. **Commit messages**: Use conventional commits
3. **Testing**: Add tests for new API endpoints
4. **Documentation**: Update README for new features

## 📝 **Migration Notes**

### **From Streamlit to Next.js**
- ✅ **Chat interface**: Fully migrated with enhanced UX
- ✅ **Session management**: Improved with proper database storage
- ✅ **Query analysis**: Enhanced with real-time updates
- 🔄 **Batch processing**: Planned for next iteration
- 🔄 **Charts/Analytics**: Will use Recharts instead of Plotly

### **Preserved Functionality**
- All existing RAG logic in `KP_RAG/Knowledge Handling/`
- CSV schema compatibility for query analysis
- Original Streamlit app available in `ui/` folder

---

## 🎉 **Ready to Use!**

The core chat interface with integrated functionality is ready for production use. The architecture supports easy extension for the remaining features while maintaining the clean, modern design and robust backend infrastructure.

Start the backend and frontend as described above, then visit http://localhost:3000/chat to begin testing! 