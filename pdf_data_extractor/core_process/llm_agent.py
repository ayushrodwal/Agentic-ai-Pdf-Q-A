import os
from typing import Dict, List, Any, Optional
from langchain_openai import AzureChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import create_react_agent
from langchain.tools import BaseTool
from langchain_core.prompts import PromptTemplate
import logging

from config import settings

logger = logging.getLogger(__name__)

class PDFQueryTool(BaseTool):
    """Tool for querying PDF content."""
    
    name: str = "pdf_query"
    description: str = "Use this tool to search and extract information from the uploaded PDF document"
    pdf_content: str = ""
    
    def __init__(self, pdf_content: str):
        super().__init__(pdf_content=pdf_content)
    
    def _run(self, query: str) -> str:
        """Execute the query against PDF content."""
        try:
            # Create a specialized prompt for PDF querying
            prompt = PromptTemplate(
                input_variables=["pdf_content", "query"],
                template="""
                You are an expert at analyzing PDF documents and extracting relevant information.
                
                PDF Content:
                {pdf_content}
                
                User Query: {query}
                
                Please provide a comprehensive and accurate answer based on the PDF content. 
                If the information is not available in the PDF, clearly state that.
                Include relevant quotes or references from the PDF when possible.
                
                Answer:
                """
            )
            
            # Use the LLM to process the query
            llm = AzureChatOpenAI(
                deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
                openai_api_version=settings.AZURE_OPENAI_API_VERSION,
                azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
                api_key=settings.AZURE_OPENAI_API_KEY,
                temperature=settings.AZURE_OPENAI_TEMPERATURE,
                max_tokens=2000
            )
            
            formatted_prompt = prompt.format(
                pdf_content=self.pdf_content[:8000],  # Limit content to avoid token limits
                query=query
            )
            
            response = llm.invoke([HumanMessage(content=formatted_prompt)])
            return response.content
            
        except Exception as e:
            logger.error(f"Error in PDF query tool: {str(e)}")
            return f"Error processing query: {str(e)}"

class PDFAnalysisAgent:
    """LangGraph agent for intelligent PDF analysis and querying."""
    
    def __init__(self):
        self.llm = AzureChatOpenAI(
            deployment_name=settings.AZURE_OPENAI_DEPLOYMENT_NAME,
            openai_api_version=settings.AZURE_OPENAI_API_VERSION,
            azure_endpoint=settings.AZURE_OPENAI_ENDPOINT,
            api_key=settings.AZURE_OPENAI_API_KEY,
            temperature=settings.AZURE_OPENAI_TEMPERATURE,
            max_tokens=2000
        )
        self.pdf_content = None
        self.query_tool = None
    
    def set_pdf_content(self, pdf_content: str):
        """Set the PDF content for analysis."""
        self.pdf_content = pdf_content
        self.query_tool = PDFQueryTool(pdf_content)
    
    def create_agent(self):
        """Create a LangGraph agent with PDF analysis capabilities."""
        if not self.query_tool:
            raise ValueError("PDF content must be set before creating agent")
        
        # Create the agent with our custom tool
        agent = create_react_agent(
            model=self.llm,
            tools=[self.query_tool]
        )
        
        return agent
    
    def _get_agent_prompt(self):
        """Get the system prompt for the agent."""
        return """You are an intelligent PDF document analyzer. Your role is to:

1. Understand user queries about PDF documents
2. Use the pdf_query tool to extract relevant information
3. Provide comprehensive, accurate answers based on the PDF content
4. If information is not available in the PDF, clearly state this
5. Include relevant quotes or references when possible
6. Be helpful and professional in your responses

You have access to a PDF document and can query it using the pdf_query tool. Always use this tool to get information from the PDF before responding to user questions.

Remember:
- Be thorough in your analysis
- Provide context when relevant
- Cite specific parts of the document when possible
- If the user asks about something not in the PDF, clearly state this
- Be conversational but professional

Current PDF content is available through the pdf_query tool."""
    
    def analyze_pdf(self, query: str) -> Dict[str, Any]:
        """Analyze PDF content based on user query."""
        try:
            if not self.pdf_content:
                return {
                    "error": "No PDF content available. Please upload a PDF first.",
                    "success": False
                }
            
            # Create agent
            agent = self.create_agent()
            
            # Run the agent
            result = agent.invoke({
                "messages": [
                    {"role": "user", "content": query}
                ]
            })
            
            # Handle the response format and extract clean content
            raw_response = str(result)
            
            # Debug: Log the result structure
            logger.info(f"Result type: {type(result)}")
            logger.info(f"Result has messages: {hasattr(result, 'messages')}")
            
            # Extract the actual answer from the response
            if isinstance(result, dict) and 'messages' in result and result['messages']:
                logger.info(f"Number of messages: {len(result['messages'])}")
                
                # Find the last meaningful message (skip tool calls, get the final answer)
                for i, message in enumerate(reversed(result['messages'])):
                    logger.info(f"Message {len(result['messages'])-i-1}: {type(message)}")
                    logger.info(f"Message content: {getattr(message, 'content', 'No content')}")
                    logger.info(f"Message name: {getattr(message, 'name', 'No name')}")
                    
                    if hasattr(message, 'content') and message.content and message.content.strip():
                        # Skip tool messages, get the final AI response
                        if not hasattr(message, 'name') or not message.name:
                            response_content = message.content
                            logger.info(f"Selected message content: {response_content}")
                            break
                else:
                    # If no clean message found, use the last message
                    response_content = result['messages'][-1].content if result['messages'][-1].content else str(result)
                    logger.info(f"Using last message content: {response_content}")
            elif hasattr(result, 'messages') and result.messages:
                logger.info(f"Number of messages: {len(result.messages)}")
                
                # Find the last meaningful message (skip tool calls, get the final answer)
                for i, message in enumerate(reversed(result.messages)):
                    logger.info(f"Message {len(result.messages)-i-1}: {type(message)}")
                    logger.info(f"Message content: {getattr(message, 'content', 'No content')}")
                    logger.info(f"Message name: {getattr(message, 'name', 'No name')}")
                    
                    if hasattr(message, 'content') and message.content and message.content.strip():
                        # Skip tool messages, get the final AI response
                        if not hasattr(message, 'name') or not message.name:
                            response_content = message.content
                            logger.info(f"Selected message content: {response_content}")
                            break
                else:
                    # If no clean message found, use the last message
                    response_content = result.messages[-1].content if result.messages[-1].content else str(result)
                    logger.info(f"Using last message content: {response_content}")
            elif hasattr(result, 'content'):
                response_content = result.content
                logger.info(f"Using result.content: {response_content}")
            else:
                response_content = str(result)
                logger.info(f"Using str(result): {response_content}")
            
            # Clean up the response if needed
            if isinstance(response_content, str):
                # Simple cleanup to remove any remaining technical artifacts
                response_content = response_content.strip()
                
                # If the response is still the raw object string, try to extract content
                if response_content.startswith('{') and 'ToolMessage' in response_content:
                    import re
                    # Extract content from ToolMessage
                    tool_pattern = r'ToolMessage.*?content:\s*["\']([^"\']+)["\']'
                    tool_match = re.search(tool_pattern, response_content, re.DOTALL | re.IGNORECASE)
                    if tool_match:
                        response_content = tool_match.group(1)
                        logger.info(f"Extracted from ToolMessage: {response_content}")
                
                # If still no meaningful content, try to extract from AIMessage
                if not response_content or response_content.startswith('{'):
                    import re
                    ai_pattern = r'AIMessage.*?content:\s*["\']([^"\']+)["\']'
                    ai_match = re.search(ai_pattern, raw_response, re.DOTALL | re.IGNORECASE)
                    if ai_match:
                        response_content = ai_match.group(1)
                        logger.info(f"Extracted from AIMessage: {response_content}")
                
                # Final fallback: if still no content, use a simple message
                if not response_content or response_content.startswith('{'):
                    response_content = "I found information about your query in the PDF. Please check the debug panel for detailed technical information."
                    logger.info("Using fallback message")
            
            return {
                "response": response_content,
                "raw_response": raw_response,
                "success": True,
                "query": query
            }
            
        except Exception as e:
            logger.error(f"Error in PDF analysis: {str(e)}")
            return {
                "error": f"Error analyzing PDF: {str(e)}",
                "success": False,
                "query": query
            }
    
    def get_pdf_summary(self) -> Dict[str, Any]:
        """Get a summary of the PDF content."""
        try:
            if not self.pdf_content:
                return {
                    "error": "No PDF content available",
                    "success": False
                }
            
            summary_prompt = f"""
            Please provide a comprehensive summary of the following PDF document:
            
            {self.pdf_content[:6000]}
            
            Include:
            1. Main topics and themes
            2. Key findings or conclusions
            3. Important data or statistics mentioned
            4. Document structure and organization
            5. Any notable insights
            
            Format your response in a clear, structured manner.
            """
            
            response = self.llm.invoke([HumanMessage(content=summary_prompt)])
            
            return {
                "summary": response.content,
                "success": True,
                "content_length": len(self.pdf_content)
            }
            
        except Exception as e:
            logger.error(f"Error generating PDF summary: {str(e)}")
            return {
                "error": f"Error generating summary: {str(e)}",
                "success": False
            } 