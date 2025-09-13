"""
Main Streamlit application for the Customer Support Copilot.
"""

import streamlit as st
import time
from typing import List, Optional

# Set up the page config first
st.set_page_config(
    page_title="Customer Support Copilot",
    page_icon="🤖", 
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import application modules after page config
from services.ticket_processor import TicketProcessor
from models.data_models import ProcessedTicket, Ticket
from utils.logging_config import setup_logging, get_logger
from config import Config

# Set up logging
setup_logging()
logger = get_logger(__name__)

class CustomerSupportApp:
    """Main application class for the Customer Support Copilot."""
    
    def __init__(self):
        """Initialize the application."""
        self.ticket_processor = TicketProcessor()
        self._initialize_session_state()
        
    def _initialize_session_state(self):
        """Initialize Streamlit session state variables."""
        if 'processed_tickets' not in st.session_state:
            st.session_state.processed_tickets = None
        if 'app_initialized' not in st.session_state:
            st.session_state.app_initialized = False
        if 'interactive_history' not in st.session_state:
            st.session_state.interactive_history = []
    
    def run(self):
        """Run the main application."""
        try:
            # Validate configuration
            Config.validate_config()
            
            # Main app header
            st.title("🤖 Customer Support Copilot")
            st.markdown("*AI-powered ticket classification and response generation for Atlan support*")
            
            # Sidebar navigation
            self._render_sidebar()
            
            # Main content area
            page = st.session_state.get('current_page', 'dashboard')
            
            if page == 'dashboard':
                self._render_dashboard()
            elif page == 'interactive':
                self._render_interactive_agent()
            elif page == 'analytics':
                self._render_analytics()
            
        except ValueError as e:
            st.error(f"Configuration Error: {e}")
            st.info("Please set up your environment variables correctly. See README.md for instructions.")
        except Exception as e:
            st.error(f"Application Error: {e}")
            logger.error(f"Application error: {e}")
    
    def _render_sidebar(self):
        """Render the sidebar navigation."""
        with st.sidebar:
            st.header("Navigation")
            
            # Page selection
            page = st.radio(
                "Choose a view:",
                options=['dashboard', 'interactive', 'analytics'],
                format_func=lambda x: {
                    'dashboard': '📊 Bulk Classification Dashboard',
                    'interactive': '💬 Interactive AI Agent', 
                    'analytics': '📈 Analytics & Statistics'
                }[x],
                key='current_page'
            )
            
            st.divider()
            
            # Configuration status
            st.subheader("System Status")
            
            # API status check
            if st.button("🔍 Check API Status"):
                with st.spinner("Checking API connection..."):
                    try:
                        from services.gemini_client import GeminiClient
                        client = GeminiClient()
                        if client.health_check():
                            st.success("✅ API connection healthy")
                        else:
                            st.error("❌ API connection failed")
                    except Exception as e:
                        st.error(f"❌ API error: {e}")
            
            # Knowledge base status
            if hasattr(self.ticket_processor.rag_service, '_knowledge_base_loaded'):
                if self.ticket_processor.rag_service._knowledge_base_loaded:
                    st.success("✅ Knowledge base loaded")
                else:
                    st.info("📚 Knowledge base: Not loaded")
            
            st.divider()
            
            # About
            st.subheader("About")
            st.markdown("""
            This AI copilot demonstrates automated ticket classification and response generation for customer support.
            
            **Features:**
            - Ticket classification (topic, sentiment, priority)
            - RAG-powered responses for specific topics
            - Routing messages for specialized topics
            """)
    
    def _render_dashboard(self):
        """Render the bulk classification dashboard."""
        st.header("📊 Bulk Ticket Classification Dashboard")
        st.markdown("View all sample tickets with AI-generated classifications")
        
        # Load and process tickets
        if st.session_state.processed_tickets is None:
            col1, col2 = st.columns([3, 1])
            
            with col1:
                st.info("Click the button to load and process all sample tickets.")
            
            with col2:
                if st.button("🚀 Process All Tickets", type="primary"):
                    st.session_state.processed_tickets = self.ticket_processor.process_tickets_bulk()
                    if st.session_state.processed_tickets:
                        st.rerun()
        
        else:
            processed_tickets = st.session_state.processed_tickets
            
            if not processed_tickets:
                st.error("No tickets were processed successfully.")
                return
            
            # Summary metrics
            self._render_dashboard_metrics(processed_tickets)
            
            st.divider()
            
            # Filters
            self._render_dashboard_filters(processed_tickets)
            
            # Tickets table
            self._render_tickets_table(processed_tickets)
    
    def _render_dashboard_metrics(self, processed_tickets: List[ProcessedTicket]):
        """Render dashboard metrics."""
        st.subheader("📈 Processing Summary")
        
        # Get statistics
        stats = self.ticket_processor.get_processing_statistics(processed_tickets)
        
        # Metrics columns
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "Total Tickets",
                stats.get('total_tickets', 0)
            )
        
        with col2:
            st.metric(
                "Avg Processing Time",
                f"{stats.get('avg_processing_time', 0):.2f}s"
            )
        
        with col3:
            st.metric(
                "RAG Responses",
                stats.get('rag_responses_generated', 0)
            )
        
        with col4:
            st.metric(
                "Routing Messages",
                stats.get('routing_messages_generated', 0)
            )
    
    def _render_dashboard_filters(self, processed_tickets: List[ProcessedTicket]):
        """Render dashboard filters."""
        col1, col2, col3 = st.columns(3)
        
        # Get unique values for filters
        all_topics = set()
        all_sentiments = set()
        all_priorities = set()
        
        for ticket in processed_tickets:
            all_topics.update(ticket.classification.topic_tags)
            all_sentiments.add(ticket.classification.sentiment)
            all_priorities.add(ticket.classification.priority)
        
        with col1:
            topic_filter = st.multiselect(
                "Filter by Topic:",
                options=sorted(all_topics),
                key="topic_filter"
            )
        
        with col2:
            sentiment_filter = st.multiselect(
                "Filter by Sentiment:",
                options=sorted(all_sentiments),
                key="sentiment_filter"
            )
        
        with col3:
            priority_filter = st.multiselect(
                "Filter by Priority:",
                options=sorted(all_priorities),
                key="priority_filter"
            )
        
        # Store filters in session state if not already set
        if 'topic_filter' not in st.session_state:
            st.session_state.topic_filter = topic_filter
        if 'sentiment_filter' not in st.session_state:
            st.session_state.sentiment_filter = sentiment_filter  
        if 'priority_filter' not in st.session_state:
            st.session_state.priority_filter = priority_filter
    
    def _render_tickets_table(self, processed_tickets: List[ProcessedTicket]):
        """Render the tickets table."""
        st.subheader("🎫 Processed Tickets")
        
        # Apply filters
        filtered_tickets = self._apply_filters(processed_tickets)
        
        st.write(f"Showing {len(filtered_tickets)} of {len(processed_tickets)} tickets")
        
        # Render tickets
        for i, ticket in enumerate(filtered_tickets):
            with st.expander(f"🎫 {ticket.ticket.id}: {ticket.ticket.subject}", expanded=False):
                self._render_single_ticket_details(ticket)
    
    def _apply_filters(self, tickets: List[ProcessedTicket]) -> List[ProcessedTicket]:
        """Apply filters to tickets."""
        filtered = tickets
        
        # Topic filter
        topic_filter = st.session_state.get('topic_filter', [])
        if topic_filter:
            filtered = [
                t for t in filtered 
                if any(topic in topic_filter for topic in t.classification.topic_tags)
            ]
        
        # Sentiment filter  
        sentiment_filter = st.session_state.get('sentiment_filter', [])
        if sentiment_filter:
            filtered = [
                t for t in filtered 
                if t.classification.sentiment in sentiment_filter
            ]
        
        # Priority filter
        priority_filter = st.session_state.get('priority_filter', [])
        if priority_filter:
            filtered = [
                t for t in filtered
                if t.classification.priority in priority_filter
            ]
        
        return filtered
    
    def _render_single_ticket_details(self, processed_ticket: ProcessedTicket):
        """Render details for a single ticket."""
        ticket = processed_ticket.ticket
        classification = processed_ticket.classification
        
        # Ticket content
        st.markdown("**📝 Ticket Content:**")
        st.text_area(
            "Subject & Body:",
            f"Subject: {ticket.subject}\n\nBody: {ticket.body}",
            height=100,
            disabled=True,
            key=f"content_{ticket.id}"
        )
        
        # Classification results
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**🏷️ Classification Results:**")
            
            # Topic tags
            topic_colors = {
                'How-to': 'blue', 'Product': 'green', 'Connector': 'orange',
                'Lineage': 'red', 'API/SDK': 'violet', 'SSO': 'cyan',
                'Glossary': 'yellow', 'Best practices': 'gray', 'Sensitive data': 'pink'
            }
            
            for topic in classification.topic_tags:
                color = topic_colors.get(topic, 'blue')
                st.markdown(f":{color}[**{topic}**]")
            
            # Sentiment and priority
            sentiment_emoji = {
                'Neutral': '😐', 'Curious': '🤔', 'Frustrated': '😤', 'Angry': '😡'
            }
            priority_emoji = {
                'P0 (High)': '🔴', 'P1 (Medium)': '🟡', 'P2 (Low)': '🟢'
            }
            
            st.write(f"**Sentiment:** {sentiment_emoji.get(classification.sentiment, '😐')} {classification.sentiment}")
            st.write(f"**Priority:** {priority_emoji.get(classification.priority, '🟡')} {classification.priority}")
            
            # Confidence scores
            if classification.confidence_scores:
                st.write("**Confidence Scores:**")
                for metric, score in classification.confidence_scores.items():
                    st.progress(score, text=f"{metric.title()}: {score:.2f}")
        
        with col2:
            st.markdown("**🤖 AI Response:**")
            
            if processed_ticket.rag_response:
                # RAG response
                st.success("📚 Knowledge-based response generated")
                st.write(processed_ticket.rag_response.answer)
                
                if processed_ticket.rag_response.sources:
                    with st.expander("📖 Sources"):
                        for source in processed_ticket.rag_response.sources:
                            st.markdown(f"- [{source}]({source})")
            else:
                # Routing message
                st.info("📤 Routing message generated")
                response = self.ticket_processor.generate_response_for_ticket(processed_ticket)
                st.write(response)
        
        # Processing time
        if processed_ticket.processing_time:
            st.caption(f"⏱️ Processed in {processed_ticket.processing_time:.2f} seconds")
    
    def _render_interactive_agent(self):
        """Render the interactive AI agent interface."""
        st.header("💬 Interactive AI Agent")
        st.markdown("Submit a new ticket or question for real-time AI analysis and response")
        
        # Input area
        with st.form("interactive_form"):
            st.subheader("✍️ Submit New Inquiry")
            
            ticket_text = st.text_area(
                "Enter your question or support request:",
                placeholder="Example: How do I connect Snowflake to Atlan? We're getting permission errors...",
                height=150
            )
            
            col1, col2 = st.columns([1, 4])
            with col1:
                submit_button = st.form_submit_button("🚀 Process Ticket", type="primary")
            
        if submit_button and ticket_text.strip():
            self._process_interactive_ticket(ticket_text)
        elif submit_button:
            st.warning("Please enter a ticket description.")
        
        # Show previous interactions
        if st.session_state.interactive_history:
            st.divider()
            st.subheader("📚 Recent Interactions")
            
            for i, interaction in enumerate(reversed(st.session_state.interactive_history)):
                with st.expander(f"Query {len(st.session_state.interactive_history) - i}: {interaction['preview']}", expanded=i == 0):
                    self._render_interactive_result(interaction['result'])
    
    def _process_interactive_ticket(self, ticket_text: str):
        """Process an interactive ticket submission."""
        with st.spinner("🤖 Processing your request..."):
            start_time = time.time()
            
            # Process the ticket
            result = self.ticket_processor.process_single_ticket(ticket_text)
            
            if result:
                # Add to history
                preview = ticket_text[:50] + "..." if len(ticket_text) > 50 else ticket_text
                st.session_state.interactive_history.append({
                    'result': result,
                    'timestamp': time.time(),
                    'preview': preview
                })
                
                # Keep only last 10 interactions
                if len(st.session_state.interactive_history) > 10:
                    st.session_state.interactive_history = st.session_state.interactive_history[-10:]
                
                st.success(f"✅ Processed in {time.time() - start_time:.2f} seconds")
                st.rerun()
            else:
                st.error("❌ Failed to process the ticket. Please try again.")
    
    def _render_interactive_result(self, processed_ticket: ProcessedTicket):
        """Render results for an interactive ticket."""
        # Two-column layout for internal analysis and final response
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.markdown("### 🔍 Internal Analysis (Backend View)")
            
            classification = processed_ticket.classification
            
            # Topic tags
            st.markdown("**📌 Topic Tags:**")
            for topic in classification.topic_tags:
                st.markdown(f"- {topic}")
            
            # Sentiment and priority
            st.markdown(f"**😊 Sentiment:** {classification.sentiment}")
            st.markdown(f"**⚡ Priority:** {classification.priority}")
            
            # Confidence scores
            if classification.confidence_scores:
                st.markdown("**📊 Confidence Scores:**")
                for metric, score in classification.confidence_scores.items():
                    st.progress(score, text=f"{metric}: {score:.2f}")
            
            # Reasoning
            if classification.reasoning:
                st.markdown("**🧠 AI Reasoning:**")
                st.write(classification.reasoning)
        
        with col2:
            st.markdown("### 💬 Final Response (Frontend View)")
            
            if processed_ticket.rag_response:
                # RAG-powered response
                st.markdown("**🎯 Response Type:** Knowledge-based answer")
                st.markdown("**📚 Response:**")
                st.write(processed_ticket.rag_response.answer)
                
                # Sources
                if processed_ticket.rag_response.sources:
                    with st.expander("📖 Sources Used"):
                        for source in processed_ticket.rag_response.sources:
                            st.markdown(f"- [{source}]({source})")
            else:
                # Routing message
                st.markdown("**🎯 Response Type:** Routing message")
                st.markdown("**📤 Response:**")
                response = self.ticket_processor.generate_response_for_ticket(processed_ticket)
                st.write(response)
    
    def _render_analytics(self):
        """Render analytics and statistics."""
        st.header("📈 Analytics & Statistics")
        
        if st.session_state.processed_tickets is None:
            st.info("Process tickets first to view analytics.")
            if st.button("🚀 Process All Tickets"):
                st.session_state.processed_tickets = self.ticket_processor.process_tickets_bulk()
                if st.session_state.processed_tickets:
                    st.rerun()
            return
        
        processed_tickets = st.session_state.processed_tickets
        stats = self.ticket_processor.get_processing_statistics(processed_tickets)
        
        # Distribution charts
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Topic Distribution")
            if stats.get('topic_distribution'):
                st.bar_chart(stats['topic_distribution'])
        
        with col2:
            st.subheader("😊 Sentiment Distribution") 
            if stats.get('sentiment_distribution'):
                st.bar_chart(stats['sentiment_distribution'])
        
        # Priority distribution
        st.subheader("⚡ Priority Distribution")
        if stats.get('priority_distribution'):
            st.bar_chart(stats['priority_distribution'])

def main():
    """Main application entry point."""
    try:
        app = CustomerSupportApp()
        app.run()
    except Exception as e:
        st.error(f"Failed to start application: {e}")
        logger.error(f"Application startup error: {e}")

if __name__ == "__main__":
    main()