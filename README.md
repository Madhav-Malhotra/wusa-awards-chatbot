# 🎓 WUSA Awards Finder

A chatbot application to help University of Waterloo students discover awards they're eligible for based on their demographic information. Built with Streamlit, LangChain, and OpenAI.


## Screenshots

### Student Interface
![Student Profile Form](screenshots/student-form.png)
*Students fill out their profile to find eligible awards*

![Student Chat Interface](screenshots/student-chat.png)
*Interactive chat with AI-powered award recommendations*

### Admin Interface
![Admin Add URLs](screenshots/admin-form.png)
*Admin can add award URLs and tags*

## Features

### 🎯 For Students
- Fill out a profile with demographic information (faculty, year, status, etc.)
- Get instant AI-powered award recommendations
- Interactive chat interface to ask questions about awards
- View detailed award information with links, amounts, and deadlines
- Personalized explanations for why each award is relevant

### 🔧 For Administrators
- Add award sources via URLs
- Tag awards with relevant categories
- Automated processing pipeline:
  - Web scraping
  - AI extraction of award details
  - Knowledge graph construction
  - Vector embeddings for semantic search
- Real-time progress tracking
- Duplicate URL detection

## Technology Stack

- **Frontend**: Streamlit
- **Backend**: Python
- **LLM**: OpenAI GPT-4o-mini (via LangChain)
- **Web Scraping**: BeautifulSoup4
- **Knowledge Graph**: NetworkX
- **Vector Store**: ChromaDB
- **Embeddings**: Sentence Transformers (HuggingFace)

## Installation

### Prerequisites
- Python 3.9-3.11
- OpenAI API key

### Local Setup

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd wusa-awards-chatbot
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   Create a `.env` file:
   ```bash
   OPENAI_API_KEY=sk-your-openai-api-key
   OPENAI_MODEL=gpt-4o-mini
   PASSWORD_HASH=your-sha256-hash-here
   ```

   Generate password hash:
   ```bash
   python -c 'import hashlib; print(hashlib.sha256("your_password".encode()).hexdigest())'
   ```

5. **Run the application**
   ```bash
   streamlit run app.py
   ```

6. **Access the app**
   - Navigate to `http://localhost:8501`
   - Enter your password
   - Choose Student or Admin mode

## Usage

### Admin Workflow

1. **Add Award Sources**
   - Switch to "Admin - Add Award Sources" mode
   - Enter award URLs (one per line)
   - Add relevant tags (comma-separated)
   - Optionally add metadata (year, deadline)
   - Click "Add Award Sources"

2. **Process Awards**
   - Click "Process All Award Sources" button
   - Watch real-time progress:
     - Scraping URLs
     - Extracting data with AI
     - Building knowledge graph
     - Creating vector embeddings
   - View metrics: new awards added, duplicates skipped

### Student Workflow

1. **Fill Profile**
   - Switch to "Student - Find Awards" mode
   - Select faculty/program, year of study, GPA range
   - Indicate student status (international/domestic)
   - Add financial need and extracurricular info
   - Click "Find Eligible Awards"

2. **Get Recommendations**
   - View initial AI-generated recommendations
   - Browse award cards with details and links
   - Ask follow-up questions in the chat
   - Click "Start Over" to create a new profile

## Project Structure

```
wusa-awards-chatbot/
├── app.py                      # Main Streamlit application
├── ui/
│   ├── admin_form.py          # Admin interface
│   └── student_form.py        # Student interface with chatbot
├── scraper/
│   ├── award_scraper.py       # Web scraping logic
│   └── data_processor.py      # LLM-based data extraction
├── knowledge_graph/
│   └── kg_builder.py          # Knowledge graph construction
├── recommender/
│   ├── vector_store.py        # ChromaDB vector store
│   └── recommendation_engine.py # AI recommendation logic
├── utils/
│   ├── auth.py                # Password authentication
│   ├── helpers.py             # Utility functions
│   └── pipeline.py            # Automated processing pipeline
├── data/                      # Local data storage (JSON, graphs)
├── chroma_db/                 # Vector embeddings database
└── requirements.txt           # Python dependencies
```

## Data Flow

1. **Admin adds URLs** → Saved to `data/award_sources.json`
2. **Pipeline processes** → Scrapes URLs → Extracts with LLM
3. **Data stored** → `data/processed_awards.json`
4. **Knowledge graph built** → `data/knowledge_graph.pkl`
5. **Vector store created** → `chroma_db/`
6. **Student queries** → Semantic search + Graph filtering → AI explanation
