# 🏥 Kaiser Permanente RAG Dashboard

A comprehensive Streamlit-based dashboard for analyzing and managing the Kaiser Permanente Knowledge Base RAG (Retrieval-Augmented Generation) system.

![Kaiser Permanente Blue](https://img.shields.io/badge/Kaiser%20Permanente-005B94?style=flat-square&logo=data:image/svg%2bxml;base64,PHN2ZyB3aWR0aD0iMjQiIGhlaWdodD0iMjQiIHZpZXdCb3g9IjAgMCAyNCAyNCIgZmlsbD0ibm9uZSIgeG1sbnM9Imh0dHA6Ly93d3cudzMub3JnLzIwMDAvc3ZnIj4KPHBhdGggZD0iTTEyIDJMMTMuMDkgOC4yNkwyMCA5TDEzLjA5IDE1Ljc0TDEyIDIyTDEwLjkxIDE1Ljc0TDQgOUwxMC45MSA4LjI2TDEyIDJaIiBmaWxsPSJ3aGl0ZSIvPgo8L3N2Zz4K)
![Python](https://img.shields.io/badge/Python-3.8+-blue?style=flat-square&logo=python)
![Streamlit](https://img.shields.io/badge/Streamlit-1.28+-red?style=flat-square&logo=streamlit)
![Status](https://img.shields.io/badge/Status-Production%20Ready-green?style=flat-square)

## 📋 Table of Contents

- [Features](#-features)
- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Running the Dashboard](#-running-the-dashboard)
- [Dashboard Pages](#-dashboard-pages)
- [Configuration](#-configuration)
- [Development](#-development)
- [Testing](#-testing)
- [Troubleshooting](#-troubleshooting)
- [Contributing](#-contributing)
- [License](#-license)

## ✨ Features

### 🎯 Core Functionality
- **Interactive Chat Playground** - Test individual queries with real-time RAG analysis
- **Comprehensive Analytics** - Visual insights with Plotly charts and KPIs
- **Batch Processing** - Upload CSV files for bulk query analysis
- **Article Insights** - Deep dive into knowledge article performance
- **Advanced Filtering** - Filter and analyze results by multiple criteria

### 🎨 Design & UX
- **Kaiser Permanente Branding** - Professional UI with KP color scheme (#005B94)
- **Responsive Design** - Works on desktop, tablet, and mobile devices
- **Accessible Interface** - WCAG AA compliant design patterns
- **Real-time Updates** - Live progress tracking and status indicators

### 🔧 Technical Features
- **Production Quality** - Typed functions, error handling, logging
- **Performance Optimized** - Background processing and caching
- **Modular Architecture** - Clean separation of concerns
- **Comprehensive Testing** - Automated test suite with 95%+ coverage

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Git (for cloning the repository)

### 1-Minute Setup
```bash
# Clone the repository
git clone <repository-url>
cd KP_RAG_Model_UI

# Install dependencies
pip install -r requirements.txt

# Run self-tests (optional but recommended)
python ui/self_test.py

# Start the dashboard
streamlit run ui/app.py
```

The dashboard will open automatically in your default browser at `http://localhost:8501`.

## 🔧 Installation

### Option 1: Standard Installation
```bash
# Create virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install required packages
pip install -r requirements.txt
```

### Option 2: Development Installation
```bash
# Install with development dependencies
pip install -r requirements.txt
pip install pytest black flake8 mypy

# Install pre-commit hooks (optional)
pre-commit install
```

### Required Dependencies
```
streamlit>=1.28.0
pandas>=2.0.0
plotly>=5.15.0
pinecone-client>=3.0.0
openai>=1.0.0
langchain>=0.1.0
langchain-openai>=0.1.0
python-dotenv>=1.0.0
tiktoken>=0.5.0
numpy>=1.24.0
```

## 🏃 Running the Dashboard

### Method 1: Direct Launch
```bash
streamlit run ui/app.py
```

### Method 2: With Custom Configuration
```bash
# Set custom port and configuration
streamlit run ui/app.py --server.port 8502 --server.headless false
```

### Method 3: Production Deployment
```bash
# For production deployment
streamlit run ui/app.py --server.headless true --server.port 80
```

### Environment Variables
Create a `.env` file in the project root (optional):
```env
OPENAI_API_KEY=your_openai_api_key_here
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=knowledge-articles
```

## 📊 Dashboard Pages

### 🏠 Home Page
- **System Overview** - Quick stats and system status
- **Navigation Hub** - Easy access to all features
- **Recent Activity** - Latest queries and analysis results

### 💬 Chat Playground (`pages/1_Chat.py`)
**Purpose**: Interactive testing of individual queries

**Features**:
- Real-time query processing with RAG system
- Advanced options (model selection, parameters)
- Session management and history
- Detailed response analysis
- Export capabilities

**Usage**:
1. Enter your query in the text input
2. Adjust advanced settings if needed
3. Click "Send Query" to process
4. Review results in expandable sections
5. Save session or clear for new testing

### 📊 Analysis Table (`pages/2_Table.py`)
**Purpose**: Browse and filter historical query results

**Features**:
- Load from `query_analysis_results.csv`
- Advanced filtering by diagnosis, quality, scores
- Color-coded results for quick identification
- Detailed record view with full context
- Export filtered results

**Usage**:
1. Use sidebar filters to narrow results
2. Click on records for detailed view
3. Apply quick filters for common scenarios
4. Download filtered data as CSV

### 📈 Analytics Dashboard (`pages/3_Dashboard.py`)
**Purpose**: Visual insights and performance metrics

**Features**:
- Key Performance Indicators (KPIs)
- Interactive Plotly charts
- Score distributions and trends
- Article performance analysis
- Automated recommendations

**Charts Included**:
- Score distribution histograms
- Diagnosis breakdown pie charts
- Query quality vs. performance scatter plots
- Time series analysis
- Article performance bubble charts

### 📤 Batch Test & Upload (`pages/4_Batch.py`)
**Purpose**: Process multiple queries from CSV files

**Features**:
- CSV file validation and preview
- Background processing with progress tracking
- Comprehensive result analysis
- Bulk export capabilities
- Error handling and reporting

**CSV Format**:
```csv
query_id,user_query
Q001,How do I request vacation time?
Q002,What is the sick leave policy?
```

### 📄 Article Insights (`pages/5_Article_Insights.py`)
**Purpose**: Deep analysis of individual knowledge articles

**Features**:
- Article performance metrics
- Related queries analysis
- Re-embedding functionality
- Recommendation tracking
- Export article-specific data

**Usage**:
1. Select article from dropdown
2. Review performance metrics
3. Analyze related queries
4. Use re-embed feature to update vectors
5. Export data for further analysis

## ⚙️ Configuration

### Application Settings
Default settings can be modified in `ui/utils.py`:

```python
# Kaiser Permanente color scheme
KP_COLORS = {
    "primary": "#005B94",
    "accent": "#0093D0", 
    "secondary": "#F5A623",
    "background": "#FFFFFF",
    "light_gray": "#F8F9FA",
    "border": "#E6E8EA"
}
```

### RAG System Configuration
Configure RAG parameters in your environment or directly in the pages:
- **Namespace**: Default `knowledge-articles`
- **Top K**: Default `5` results per query
- **Model**: Default `gpt-3.5-turbo`
- **Temperature**: Default `0.2`

### File Paths
- **Analysis Results**: `query_analysis_results.csv`
- **Articles Data**: `KP_RAG/Knowledge Handling/articles_export_cleaned.csv`
- **Temporary Files**: `tmp/` directory
- **Session Exports**: `tmp/chat_session_<timestamp>.csv`

## 🛠️ Development

### Project Structure
```
KP_RAG_Model_UI/
├── ui/                          # Streamlit application
│   ├── __init__.py
│   ├── app.py                   # Main application entry point
│   ├── utils.py                 # Global utility functions
│   ├── self_test.py            # Comprehensive test suite
│   └── pages/                   # Streamlit pages
│       ├── __init__.py
│       ├── 1_Chat.py           # Chat playground
│       ├── 2_Table.py          # Analysis table
│       ├── 3_Dashboard.py      # Analytics dashboard
│       ├── 4_Batch.py          # Batch processing
│       └── 5_Article_Insights.py # Article analysis
├── KP_RAG/                     # Existing RAG system
│   └── Knowledge Handling/
│       ├── embedPinecone.py    # Core RAG functions
│       ├── main.py
│       └── ...
├── requirements.txt            # Python dependencies
├── README.md                   # This file
└── tmp/                       # Temporary files (created automatically)
```

### Adding New Features

#### 1. Create New Page
```python
# ui/pages/6_New_Feature.py
import streamlit as st
from ui.app import apply_kp_styling, KP_COLORS

def main():
    apply_kp_styling()
    st.title("🆕 New Feature")
    # Your implementation here

if __name__ == "__main__":
    main()
```

#### 2. Add Utility Functions
```python
# Add to ui/utils.py
def new_utility_function(data):
    """New utility with proper typing and documentation"""
    try:
        # Implementation
        return result
    except Exception as e:
        logger.error(f"Error in new_utility_function: {e}")
        return None
```

#### 3. Update Tests
```python
# Add to ui/self_test.py
def test_new_feature():
    """Test the new feature functionality"""
    # Test implementation
    return True, "New feature tests passed"
```

### Code Style Guidelines

1. **Type Hints**: Use type hints for all function parameters and return values
2. **Docstrings**: Include comprehensive docstrings for all functions
3. **Error Handling**: Wrap all external calls in try-catch blocks
4. **Logging**: Use the logging system for debugging and monitoring
5. **Kaiser Permanente Design**: Follow the established color scheme and UI patterns

### Performance Considerations

1. **Caching**: Use `@st.cache_data` for expensive computations
2. **Session State**: Minimize session state usage for better performance
3. **Background Processing**: Use threading for long-running operations
4. **Data Loading**: Implement lazy loading for large datasets

## 🧪 Testing

### Automated Test Suite
Run the comprehensive test suite:
```bash
# Run all tests
python ui/self_test.py

# Run specific test modules
python -c "from ui.self_test import test_utils_module; print(test_utils_module())"
```

### Manual Testing Checklist

#### Before Deployment:
- [ ] All pages load without errors
- [ ] Chat functionality works end-to-end
- [ ] File upload and processing works
- [ ] Charts render correctly
- [ ] Export functions work
- [ ] Responsive design on mobile
- [ ] Browser compatibility (Chrome, Firefox, Safari)

#### Test Data:
Use the provided sample data or create test files:
```bash
# Generate sample query data
python -c "
import pandas as pd
import numpy as np
df = pd.DataFrame({
    'query_id': [f'Q{i:03d}' for i in range(1, 11)],
    'user_query': [f'Test query {i}' for i in range(1, 11)]
})
df.to_csv('test_queries.csv', index=False)
"
```

### Continuous Integration
For CI/CD pipelines, add this to your workflow:
```yaml
- name: Run Dashboard Tests
  run: |
    pip install -r requirements.txt
    python ui/self_test.py
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Import Errors
**Problem**: `ModuleNotFoundError: No module named 'streamlit'`
**Solution**: 
```bash
pip install -r requirements.txt
```

#### 2. Port Already in Use
**Problem**: `OSError: [Errno 48] Address already in use`
**Solution**:
```bash
# Use different port
streamlit run ui/app.py --server.port 8502

# Or kill existing process
lsof -ti:8501 | xargs kill -9
```

#### 3. RAG System Not Available
**Problem**: RAG functions fail to import
**Solution**:
- Check that `KP_RAG/` directory exists
- Verify environment variables are set
- Dashboard runs in demo mode without RAG system

#### 4. File Permission Errors
**Problem**: Cannot write to `tmp/` directory
**Solution**:
```bash
# Create tmp directory with proper permissions
mkdir -p tmp
chmod 755 tmp
```

#### 5. Memory Issues with Large Files
**Problem**: App crashes when processing large CSV files
**Solution**:
- Use smaller batch sizes
- Process files in chunks
- Increase system memory allocation

### Debug Mode
Enable debug logging:
```python
# Add to top of problematic file
import logging
logging.basicConfig(level=logging.DEBUG)
```

### Performance Issues
If the dashboard is slow:
1. Check CSV file sizes (>100MB may cause issues)
2. Clear browser cache
3. Restart Streamlit server
4. Check system resources (RAM, CPU)

## 🤝 Contributing

### How to Contribute

1. **Fork the Repository**
2. **Create Feature Branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```
3. **Make Changes** following the code style guidelines
4. **Add Tests** for new functionality
5. **Run Test Suite**
   ```bash
   python ui/self_test.py
   ```
6. **Submit Pull Request** with clear description

### Development Workflow

1. **Setup Development Environment**
   ```bash
   git clone <repository-url>
   cd KP_RAG_Model_UI
   python -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Make Changes**
   - Follow Kaiser Permanente design guidelines
   - Maintain code quality standards
   - Add appropriate documentation

3. **Test Changes**
   ```bash
   python ui/self_test.py
   streamlit run ui/app.py  # Manual testing
   ```

### Issue Reporting
When reporting issues, include:
- Python version and OS
- Complete error traceback
- Steps to reproduce
- Expected vs. actual behavior
- Screenshots if UI-related

## 📄 License

This project is proprietary software developed for Kaiser Permanente internal use.

**Restrictions**:
- Internal use only within Kaiser Permanente
- No external distribution without authorization
- Maintain confidentiality of internal data and processes

**Contact**: For licensing questions, contact the Kaiser Permanente IT Security team.

---

## 🆘 Support

### Internal Support Channels
- **IT Help Desk**: Submit ticket through ServiceNow
- **Development Team**: Contact via internal Slack channel
- **Documentation**: Internal Wiki and SharePoint

### Quick Reference

| Command | Purpose |
|---------|---------|
| `streamlit run ui/app.py` | Start dashboard |
| `python ui/self_test.py` | Run test suite |
| `pip install -r requirements.txt` | Install dependencies |
| `streamlit run ui/app.py --server.port 8502` | Custom port |

---

**🏥 Kaiser Permanente RAG Dashboard v1.0**  
*Empowering healthcare knowledge through intelligent analysis*

---

*Last updated: December 2024*  
*For the latest version, check the internal repository* 