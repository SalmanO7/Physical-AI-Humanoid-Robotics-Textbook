import os
import sys
import subprocess
import threading
import time
import requests
from dotenv import load_dotenv
from setup import main as setup_main


def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import fastapi
        import uvicorn
        import sqlalchemy
        import qdrant_client
        import sentence_transformers
        import openai
        print("✓ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing dependency: {e}")
        return False


def check_database_connection():
    """Check if database connection is working"""
    try:
        from config.database import engine
        # Try to connect to the database
        with engine.connect() as conn:
            pass
        print("✓ Database connection successful")
        return True
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        return False


def check_vector_store_connection():
    """Check if vector store connection is working"""
    try:
        from services.vector_store import vector_store
        count = vector_store.get_embedding_count()
        print(f"✓ Vector store connection successful, embeddings count: {count}")
        return True
    except Exception as e:
        print(f"✗ Vector store connection failed: {e}")
        return False


def wait_for_server(url, timeout=30):
    """Wait for the server to start"""
    start_time = time.time()
    while time.time() - start_time < timeout:
        try:
            response = requests.get(url, timeout=5)
            if response.status_code == 200:
                return True
        except:
            pass
        time.sleep(1)
    return False


def main():
    """Main function to run the RAG chatbot server"""
    print("Starting Physical AI & Humanoid Robotics RAG Chatbot Server...")

    # Load environment variables
    load_dotenv()

    # Check dependencies
    if not check_dependencies():
        print("Please install missing dependencies using: pip install -r requirements.txt")
        return False

    # Check connections
    print("\nChecking connections...")
    db_ok = check_database_connection()
    vector_ok = check_vector_store_connection()

    if not db_ok or not vector_ok:
        print("\nConnection issues detected. Running setup...")
        if not setup_main():
            print("Setup failed. Please check your configuration.")
            return False

    # Start the server
    print("\nStarting FastAPI server...")

    # Set environment variables for uvicorn
    os.environ["PYTHONPATH"] = os.path.dirname(os.path.abspath(__file__))

    # Start uvicorn server
    cmd = [
        sys.executable, "-m", "uvicorn",
        "main:app",
        "--host", "0.0.0.0",
        "--port", os.getenv("PORT", "8000"),
        "--reload"  # Enable auto-reload during development
    ]

    print(f"Running command: {' '.join(cmd)}")

    try:
        # Start the server process
        process = subprocess.Popen(cmd)

        # Wait for server to start
        server_url = f"http://localhost:{os.getenv('PORT', '8000')}/health"
        print(f"Waiting for server to start at {server_url}...")

        if wait_for_server(server_url):
            print(f"\n✓ Server is running at http://localhost:{os.getenv('PORT', '8000')}")
            print(f"✓ API documentation available at http://localhost:{os.getenv('PORT', '8000')}/docs")
            print("\nPress Ctrl+C to stop the server")

            # Wait for process to finish
            process.wait()
        else:
            print(f"\n✗ Server failed to start within timeout period")
            process.terminate()
            return False

    except KeyboardInterrupt:
        print("\n\nShutting down server...")
        process.terminate()
        process.wait()
        print("Server stopped.")
    except Exception as e:
        print(f"\nError starting server: {e}")
        return False

    return True


if __name__ == "__main__":
    success = main()
    if not success:
        print("\nServer failed to start. Please check the error messages above.")
        sys.exit(1)