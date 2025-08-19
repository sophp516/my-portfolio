from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from langchain_core.messages import HumanMessage
from langgraph.prebuilt import create_react_agent
from utils.graph import graph
from utils.logger import logger
import uuid, time, os, json, requests


# ============================================================================
# Model Management
# ============================================================================

def ensure_model_available():
    """Ensure the Mistral model is available in Ollama"""
    ollama_url = os.getenv('OLLAMA_BASE_URL')
    
    # Wait for Ollama to be ready
    print("Waiting for Ollama to be ready...")
    max_retries = 60  # Increased retries
    retry_count = 0
    
    while retry_count < max_retries:
        try:
            response = requests.get(f"{ollama_url}/api/tags", timeout=10)  # Increased timeout
            if response.status_code == 200:
                print("Ollama is ready!")
                break
        except Exception as e:
            print(f"Waiting for Ollama... (attempt {retry_count + 1}/{max_retries})")
            retry_count += 1
            time.sleep(5)  # Increased sleep time
    
    if retry_count >= max_retries:
        print("Error: Ollama is not responding after maximum retries")
        print("Container will continue running for debugging...")
        return
    
    try:
        # Check if model is already available
        response = requests.get(f"{ollama_url}/api/tags")
        if response.status_code == 200:
            models = response.json().get('models', [])
            if any('mistral' in model.get('name', '').lower() for model in models):
                print("Mistral model already available")
                return
        
        # Pull the model if not available
        print("Pulling Mistral model...")
        response = requests.post(f"{ollama_url}/api/pull", json={"name": "mistral"})
        if response.status_code == 200:
            print("Mistral model pulled successfully")
        else:
            print(f"Failed to pull model: {response.status_code}")
    except Exception as e:
        print(f"Error ensuring model availability: {e}")


# ============================================================================
# Message Processing
# ============================================================================

def process_message(message):
    """Process a message and return response"""
    thread_id = uuid.uuid4()
    config = {"thread_id": thread_id}
    
    # Convert string message to proper message format
    if isinstance(message, str):
        message = HumanMessage(content=message)
    
    try:

        gathered_message = ""
        for msg, _ in graph.invoke({"messages": [message]}, config=config, stream_mode="messages"):
            gathered_message += msg.content
        # Handle different message types
        if gathered_message:
            return {"response": gathered_message}
        else:
            return {"response": "No response generated"}
    except Exception as e:
        print(f"Error in process_message: {e}")
        return {"error": str(e)}

# ============================================================================
# Flask Application
# ============================================================================

def create_flask_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    CORS(app)
    
    @app.route('/chat', methods=['POST'])
    def chat_endpoint():
        """Handle regular chat requests"""
        start_time = time.time()
        
        data = request.get_json()
        message = data.get('message')
        if not message:
            return jsonify({"error": "Message is required"}), 400
        
        # Get user info for logging
        user_ip = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')
        session_id = request.headers.get('X-Session-ID', str(uuid.uuid4()))
        
        result = process_message(message)
        response_time_ms = int((time.time() - start_time) * 1000)
        
        # Log the interaction
        if 'response' in result:
            logger.log_interaction(
                question=message,
                response=result['response'],
                response_time_ms=response_time_ms,
                user_ip=user_ip,
                user_agent=user_agent,
                session_id=session_id
            )
        
        return jsonify(result)


    @app.route('/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({"status": "healthy"})
    
    @app.route('/analytics', methods=['GET'])
    def get_analytics():
        """Get analytics data"""
        days = request.args.get('days', 30, type=int)
        analytics = logger.get_analytics(days)
        return jsonify({"analytics": analytics})
    
    @app.route('/recent-questions', methods=['GET'])
    def get_recent_questions():
        """Get recent questions"""
        limit = request.args.get('limit', 10, type=int)
        questions = logger.get_recent_questions(limit)
        return jsonify({"questions": questions})
    
    return app

# Initialize Flask app
app = create_flask_app()

# ============================================================================
# CLI Interface
# ============================================================================

def chat():
    """Command-line chat interface"""
    thread_id = uuid.uuid4()

    while True:
        user_input = input("User: ")
        if user_input.lower() in ("exit", "quit"):
            break

        config = {
            "thread_id": thread_id,
        }

        try:
            for msg, metadata in graph.invoke({"messages": [user_input]}, config=config, stream_mode="messages"):
                msg.pretty_print()

        except Exception as e:
            print(f"\nError: {e}")

        print("\n")

# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Main function to start the application"""
    try:
        # Ensure model is available before starting
        ensure_model_available()
        
        # Initialize vectorstore after Ollama is ready
        try:
            from utils.vectorstore import get_vectorstore
            print("Initializing vectorstore...")
            get_vectorstore()
            print("Vectorstore initialized successfully!")
        except Exception as e:
            print(f"Warning: Failed to initialize vectorstore: {e}")
            print("Agent will start without vectorstore functionality")
        
        print("Starting Flask server on port 8001...")
        app.run(host='0.0.0.0', port=8001, debug=False)
    except KeyboardInterrupt:
        print("\nGoodbye!")
    except Exception as e:
        print(f"Error starting agent: {e}")
        # Keep container running for debugging
        print("Container will stay running for debugging...")
        while True:
            time.sleep(10)

if __name__ == "__main__":
    main()
