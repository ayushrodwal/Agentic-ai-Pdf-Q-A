import streamlit as st
import os
import tempfile
import logging
from datetime import datetime
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

# Import our modules
from config import settings
from core_process.pdf_processor import PDFProcessor
from core_process.llm_agent import PDFAnalysisAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="PDF Data Extractor",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .sub-header {
        font-size: 1.5rem;
        color: #2c3e50;
        margin-bottom: 1rem;
    }
    .info-box {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #28a745;
        margin: 1rem 0;
    }
    .error-box {
        background-color: #f8d7da;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #dc3545;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 0.5rem;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'pdf_data' not in st.session_state:
    st.session_state.pdf_data = None
if 'agent' not in st.session_state:
    st.session_state.agent = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'pdf_metadata' not in st.session_state:
    st.session_state.pdf_metadata = None
if 'debug_info' not in st.session_state:
    st.session_state.debug_info = []

def initialize_components():
    """Initialize PDF processor and agent components."""
    try:
        pdf_processor = PDFProcessor(max_file_size_mb=settings.MAX_FILE_SIZE_MB)
        agent = PDFAnalysisAgent()
        return pdf_processor, agent
    except Exception as e:
        st.error(f"Error initializing components: {str(e)}")
        return None, None

def display_header():
    """Display the main header."""
    st.markdown('<h1 class="main-header">📄sPDF Data Extractor</h1>', unsafe_allow_html=True)
    st.markdown('<p style="text-align: center; font-size: 1.2rem; color: #666;">Intelligent PDF Analysis with LangGraph & Azure OpenAI</p>', unsafe_allow_html=True)

def display_sidebar():
    """Display sidebar with information and controls."""
    with st.sidebar:
        st.markdown("### 🔧 Configuration")
        st.info(f"**Azure OpenAI Endpoint:** {settings.AZURE_OPENAI_ENDPOINT}")
        st.info(f"**Model:** {settings.AZURE_OPENAI_DEPLOYMENT_NAME}")
        st.info(f"**Max File Size:** {settings.MAX_FILE_SIZE_MB}MB")
        
        st.markdown("### 📊 Current Status")
        if st.session_state.pdf_data:
            st.success("✅ PDF Loaded")
            st.metric("Pages", st.session_state.pdf_metadata['num_pages'])
            st.metric("Text Length", f"{st.session_state.pdf_data['total_text_length']:,} chars")
        else:
            st.warning("⚠️ No PDF Loaded")
        
        st.markdown("### 💡 Quick Actions")
        if st.button("🔄 Reset Session", type="secondary"):
            st.session_state.pdf_data = None
            st.session_state.agent = None
            st.session_state.chat_history = []
            st.session_state.pdf_metadata = None
            st.session_state.debug_info = []
            st.rerun()
        
        # Debug panel
        if st.session_state.debug_info:
            st.markdown("### 🔧 Debug Information")
            with st.expander("View Technical Details", expanded=False):
                for i, debug_item in enumerate(st.session_state.debug_info):
                    st.markdown(f"**Query {i+1}:** {debug_item['query']}")
                    st.markdown(f"**Raw Response:**")
                    st.code(debug_item['raw_response'], language='text')
                    st.markdown("---")

def upload_pdf_section():
    """Handle PDF upload and processing."""
    st.markdown('<h2 class="sub-header">📤 Upload PDF Document</h2>', unsafe_allow_html=True)
    
    uploaded_file = st.file_uploader(
        "Choose a PDF file",
        type=['pdf'],
        help="Upload a PDF file to analyze (max 50MB)"
    )
    
    if uploaded_file is not None:
        try:
            # Initialize components
            pdf_processor, agent = initialize_components()
            if not pdf_processor or not agent:
                return
            
            # Save uploaded file
            with st.spinner("Processing PDF..."):
                temp_file_path = pdf_processor.save_uploaded_file(uploaded_file, settings.UPLOAD_FOLDER)
                
                # Validate file
                is_valid, validation_message = pdf_processor.validate_pdf_file(temp_file_path)
                
                if not is_valid:
                    st.error(f"❌ {validation_message}")
                    pdf_processor.cleanup_file(temp_file_path)
                    return
                
                # Extract text from PDF
                pdf_data = pdf_processor.extract_text_from_pdf(temp_file_path)
                
                # Store in session state
                st.session_state.pdf_data = pdf_data
                st.session_state.pdf_metadata = pdf_data['metadata']
                
                # Initialize agent with PDF content
                agent.set_pdf_content(pdf_data['full_text'])
                st.session_state.agent = agent
                
                # Cleanup temporary file
                pdf_processor.cleanup_file(temp_file_path)
                
                st.success(f"✅ PDF processed successfully! {pdf_data['metadata']['num_pages']} pages extracted.")
                
        except Exception as e:
            st.error(f"❌ Error processing PDF: {str(e)}")
            logger.error(f"PDF processing error: {str(e)}")

def display_pdf_metadata():
    """Display PDF metadata and statistics."""
    if st.session_state.pdf_metadata:
        st.markdown('<h2 class="sub-header">📋 Document Information</h2>', unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Pages", st.session_state.pdf_metadata['num_pages'])
        
        with col2:
            st.metric("Total Characters", f"{st.session_state.pdf_data['total_text_length']:,}")
        
        with col3:
            st.metric("File Name", st.session_state.pdf_data['file_name'])
        
        with col4:
            st.metric("Processing Time", "Complete")
        
        # Display metadata details
        with st.expander("📄 Document Metadata"):
            metadata = st.session_state.pdf_metadata
            if metadata.get('title'):
                st.write(f"**Title:** {metadata['title']}")
            if metadata.get('author'):
                st.write(f"**Author:** {metadata['author']}")
            if metadata.get('subject'):
                st.write(f"**Subject:** {metadata['subject']}")
            if metadata.get('creator'):
                st.write(f"**Creator:** {metadata['creator']}")

def display_pdf_summary():
    """Display PDF summary using AI."""
    if st.session_state.agent and st.session_state.pdf_data:
        st.markdown('<h2 class="sub-header">🤖 AI-Generated Summary</h2>', unsafe_allow_html=True)
        
        if st.button("📝 Generate Summary", type="primary"):
            with st.spinner("Generating AI summary..."):
                summary_result = st.session_state.agent.get_pdf_summary()
                
                if summary_result['success']:
                    st.markdown('<div class="success-box">', unsafe_allow_html=True)
                    st.markdown("### 📋 Document Summary")
                    st.write(summary_result['summary'])
                    st.markdown('</div>', unsafe_allow_html=True)
                else:
                    st.error(f"❌ {summary_result['error']}")

def chat_interface():
    """Display chat interface for querying PDF."""
    if st.session_state.agent and st.session_state.pdf_data:
        st.markdown('<h2 class="sub-header">💬 Ask Questions About Your PDF</h2>', unsafe_allow_html=True)
        
        # Chat input
        user_query = st.text_input(
            "Ask a question about your PDF document:",
            placeholder="e.g., What are the main findings? What data is presented?",
            key="user_query"
        )
        
        if st.button("🔍 Ask AI", type="primary") and user_query:
            with st.spinner("Analyzing your question..."):
                # Add user message to chat history
                st.session_state.chat_history.append({
                    "role": "user",
                    "content": user_query,
                    "timestamp": datetime.now()
                })
                
                # Get AI response
                analysis_result = st.session_state.agent.analyze_pdf(user_query)
                
                if analysis_result['success']:
                    # Add AI response to chat history
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": analysis_result['response'],
                        "timestamp": datetime.now()
                    })
                    
                    # Store debug information
                    st.session_state.debug_info.append({
                        "query": user_query,
                        "raw_response": analysis_result.get('raw_response', 'No raw response available')
                    })
                else:
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": f"Error: {analysis_result['error']}",
                        "timestamp": datetime.now()
                    })
        
        # Display chat history
        if st.session_state.chat_history:
            st.markdown("### 💭 Conversation History")
            
            for i, message in enumerate(st.session_state.chat_history):
                if message["role"] == "user":
                    st.markdown(f"""
                    <div style="background-color: #e3f2fd; padding: 10px; border-radius: 10px; margin: 5px 0;">
                        <strong>You:</strong> {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div style="background-color: #f3e5f5; padding: 10px; border-radius: 10px; margin: 5px 0;">
                        <strong>AI:</strong> {message["content"]}
                    </div>
                    """, unsafe_allow_html=True)
        
        # Clear chat button
        if st.session_state.chat_history and st.button("🗑️ Clear Chat History"):
            st.session_state.chat_history = []
            st.rerun()

def display_analytics():
    """Display analytics and visualizations."""
    if st.session_state.pdf_data:
        st.markdown('<h2 class="sub-header">📊 Document Analytics</h2>', unsafe_allow_html=True)
        
        # Page length analysis
        pages_data = st.session_state.pdf_data['pages']
        page_lengths = [page['text_length'] for page in pages_data]
        page_numbers = [page['page_number'] for page in pages_data]
        
        # Create visualization
        fig = go.Figure()
        fig.add_trace(go.Bar(
            x=page_numbers,
            y=page_lengths,
            name='Characters per Page',
            marker_color='#1f77b4'
        ))
        
        fig.update_layout(
            title="Document Structure - Characters per Page",
            xaxis_title="Page Number",
            yaxis_title="Number of Characters",
            height=400
        )
        
        st.plotly_chart(fig, use_container_width=True)
        
        # Statistics
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Average Page Length", f"{sum(page_lengths) // len(page_lengths):,} chars")
        
        with col2:
            st.metric("Longest Page", f"{max(page_lengths):,} chars")
        
        with col3:
            st.metric("Shortest Page", f"{min(page_lengths):,} chars")

def main():
    """Main application function."""
    try:
        # Display header
        display_header()
        
        # Display sidebar
        display_sidebar()
        
        # Main content area
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Upload section
            upload_pdf_section()
            
            # Display metadata if PDF is loaded
            if st.session_state.pdf_metadata:
                display_pdf_metadata()
                display_pdf_summary()
                chat_interface()
        
        with col2:
            # Analytics section
            if st.session_state.pdf_data:
                display_analytics()
        
        # Footer
        st.markdown("---")
        st.markdown(
            '<p style="text-align: center; color: #666;">Built with ❤️ using Streamlit, LangGraph, and Azure OpenAI</p>',
            unsafe_allow_html=True
        )
        
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        logger.error(f"Main application error: {str(e)}")

if __name__ == "__main__":
    main()
