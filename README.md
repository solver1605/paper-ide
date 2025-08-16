# Paper IDE - AI-Powered Research Assistant

A comprehensive ML research assistant that combines paper discovery, analysis, and prototype development with integrated Jupyter notebook capabilities and intelligent paper dependency mapping.

## 🌟 Features

### Core Functionality
- **Intelligent Paper Feed**: Personalized paper recommendations based on research interests
- **AI-Powered Analysis**: Automatic summarization, key insights extraction, and methodology explanation
- **Paper Dependency Trees**: Visual representation of paper relationships and prerequisites
- **Interactive Q&A**: Context-aware chat about specific papers with citation awareness
- **Code Generation**: AI-powered prototype generation from paper descriptions
- **Integrated Jupyter Environment**: Seamless notebook experience with AI assistance

### Key Innovations
- **Smart Prerequisite Detection**: AI identifies which papers you need to read first
- **Reading Order Optimization**: Recommended sequence for understanding complex topics
- **Concept Evolution Tracking**: See how ideas developed across different papers
- **Citation Context Analysis**: Understand how and why papers cite each other

## 🏗 Architecture

### System Components
1. **Backend API** - FastAPI with AI agents and paper processing
2. **Database Layer** - PostgreSQL for papers, Neo4j for dependency graphs
3. **AI Agents** - Specialized agents for different tasks
4. **Frontend** - React/Next.js with interactive visualizations
5. **Jupyter Integration** - Custom kernels and notebook templates

### Tech Stack
- **Backend**: FastAPI, Python, LangChain, NetworkX
- **Database**: PostgreSQL, Neo4j, Redis
- **AI/ML**: OpenAI GPT-4, Sentence Transformers, spaCy
- **Frontend**: Next.js, React, TypeScript, D3.js
- **Infrastructure**: Docker, Docker Compose

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- OpenAI API Key
- At least 8GB RAM

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd paper-ide
   ```

2. **Set up environment variables**
   ```bash
   cp backend/.env.example backend/.env
   # Edit backend/.env with your API keys
   ```

3. **Start the development environment**
   ```bash
   docker-compose up -d
   ```

4. **Access the services**
   - Backend API: http://localhost:8000
   - Frontend: http://localhost:3000
   - Jupyter Lab: http://localhost:8888 (token: `paper_ide_token`)
   - Neo4j Browser: http://localhost:7474

### Development Setup

1. **Backend development**
   ```bash
   cd backend
   pip install -r requirements.txt
   python -m spacy download en_core_web_sm
   uvicorn app.main:app --reload
   ```

2. **Frontend development**
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## 📖 Usage

### 1. Upload Papers
- Upload PDF files or add papers via arXiv ID
- System automatically extracts text and metadata

### 2. Explore Dependencies
- View interactive dependency trees
- Get reading recommendations
- Understand prerequisite chains

### 3. Interactive Analysis
- Ask questions about papers
- Get AI-powered explanations
- Explore methodology and insights

### 4. Generate Code
- Request implementation prototypes
- Get code with proper citations
- Use integrated Jupyter environment

## 🔧 API Endpoints

### Papers
- `GET /api/v1/papers/` - List papers
- `POST /api/v1/papers/` - Create paper
- `GET /api/v1/papers/{id}` - Get paper details

### Dependencies
- `GET /api/v1/dependencies/tree/{paper_id}` - Get dependency tree
- `GET /api/v1/dependencies/reading-order/{paper_id}` - Get reading order
- `POST /api/v1/dependencies/extract-citations/{paper_id}` - Extract citations

### Chat & Analysis
- `POST /api/v1/chat/` - Create chat session
- `GET /api/v1/chat/{session_id}/messages` - Get messages

## 🧠 AI Agents

### Paper Analysis Agent
- Extracts key insights and methodology
- Generates summaries and explanations
- Identifies core contributions

### Dependency Mapping Agent
- Analyzes citation relationships
- Determines prerequisite requirements
- Builds knowledge dependency graphs

### Q&A Agent
- Answers questions with paper context
- Provides citations and references
- Suggests follow-up questions

### Code Generation Agent
- Creates implementations from paper descriptions
- Includes proper citations in code
- Supports multiple ML frameworks

## 📊 Database Schema

### Core Models
- **Papers**: Title, authors, abstract, full text, metadata
- **Dependencies**: Citation relationships with importance scores
- **Chat Sessions**: Q&A conversations with context
- **Users**: Preferences and interaction history

### Graph Database
- **Nodes**: Papers with metadata
- **Edges**: Citation relationships with context
- **Properties**: Importance, prerequisite flags, similarity scores

## 🔮 Future Enhancements

- **Multi-modal Understanding**: Support for figures and equations
- **Collaborative Features**: Shared paper collections and annotations
- **Advanced Visualization**: 3D dependency graphs and concept maps
- **Integration**: GitHub, arXiv, Google Scholar sync
- **Mobile App**: Paper reading and note-taking on mobile

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- arXiv for paper access
- Semantic Scholar for metadata
- OpenAI for language models
- The research community for inspiration

## 📞 Support

For questions or issues:
- Create an issue on GitHub
- Check the documentation
- Join our Discord community

---

**Happy Research! 🔬✨**
