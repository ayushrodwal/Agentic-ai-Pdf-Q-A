# PDF Data Extractor

A professional-grade PDF analysis application built with Streamlit, LangGraph, and Azure OpenAI. This application allows users to upload PDF documents and interact with them using natural language queries powered by intelligent AI agents.

## 🚀 Features

- **📄 PDF Upload & Processing**: Secure PDF file upload with validation
- **🤖 AI-Powered Analysis**: Intelligent document analysis using LangGraph agents
- **💬 Natural Language Queries**: Ask questions about your PDF documents
- **📊 Document Analytics**: Visual analytics and document statistics
- **📋 AI-Generated Summaries**: Automatic document summarization
- **🎨 Professional UI**: Modern, responsive interface with real-time feedback

## 🏗️ Architecture

```
pdf_data_extractor/
├── config.py                 # Configuration management
├── main.py                   # Streamlit application
├── requirements.txt          # Python dependencies
├── README.md                # Project documentation
├── core_process/
│   ├── __init__.py
│   ├── pdf_processor.py     # PDF processing logic
│   ├── llm_agent.py        # LangGraph agent implementation
│   └── tools/
│       └── __init__.py
├── data_set/
│   └── __init__.py
├── uploads/                 # Uploaded files (auto-created)
└── temp/                    # Temporary files (auto-created)
```

## 🛠️ Technology Stack

- **Frontend**: Streamlit
- **AI Framework**: LangGraph + LangChain
- **LLM Provider**: Azure OpenAI
- **PDF Processing**: PyPDF2
- **Data Visualization**: Plotly
- **Configuration**: Pydantic

## 📋 Prerequisites

- Python 3.8+
- Azure OpenAI account with API access
- Required Azure OpenAI environment variables

## 🔧 Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd pdf_data_extractor
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**:
   ```bash
   # Windows PowerShell
   $env:AZURE_OPENAI_ENDPOINT = ""
   $env:AZURE_OPENAI_API_KEY = ""
   $env:AZURE_OPENAI_API_VERSION = ""
   $env:AZURE_OPENAI_DEPLOYMENT_NAME = ""
   $env:AZURE_OPENAI_TEMPERATURE = "0"
   ```

4. **Run the application**:
   ```bash
   streamlit run main.py
   ```

## 🎯 Usage

1. **Upload PDF**: Use the file uploader to select a PDF document
2. **View Metadata**: Check document information and statistics
3. **Generate Summary**: Click "Generate Summary" for AI-powered document overview
4. **Ask Questions**: Use the chat interface to query your document
5. **View Analytics**: Explore document structure and analytics

## 🔍 Key Components

### PDF Processor (`core_process/pdf_processor.py`)
- Handles PDF file validation and processing
- Extracts text content and metadata
- Manages file uploads and cleanup

### LLM Agent (`core_process/llm_agent.py`)
- Implements LangGraph agent for intelligent analysis
- Provides custom PDF query tools
- Handles natural language processing

### Configuration (`config.py`)
- Centralized configuration management
- Azure OpenAI settings
- Application parameters

## 🎨 UI Features

- **Responsive Design**: Works on desktop and mobile
- **Real-time Feedback**: Loading indicators and status updates
- **Interactive Analytics**: Plotly charts and visualizations
- **Chat Interface**: Conversational AI interaction
- **Session Management**: Persistent state across interactions

## 🔒 Security Features

- File size validation (50MB limit)
- File type validation (PDF only)
- Temporary file cleanup
- Secure API key management

## 📊 Analytics & Insights

- Document structure visualization
- Page-by-page character analysis
- Document metadata extraction
- AI-generated summaries
- Query response tracking

## 🚀 Deployment

### Local Development
```bash
streamlit run main.py --server.port 8501
```

### Production Considerations
- Set up proper environment variables
- Configure Azure OpenAI quotas
- Implement proper logging
- Add error monitoring
- Consider containerization with Docker

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Check the documentation
- Review the code comments
- Open an issue on GitHub

## 🔄 Updates

- **v1.0.0**: Initial release with core functionality
- LangGraph integration for intelligent agents
- Azure OpenAI integration
- Professional UI/UX design

---

**Built with ❤️ using Streamlit, LangGraph, and Azure OpenAI** 