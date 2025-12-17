import os
import subprocess
import sys
from pathlib import Path


def install_dependencies():
    """Install required Python packages"""
    print("Installing Python dependencies...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])


def create_directories():
    """Create necessary directories"""
    directories = [
        "logs",
        "data",
        "uploads"
    ]

    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"Created directory: {directory}")


def setup_database():
    """Initialize the database"""
    print("Setting up database...")

    # Import and create database tables
    try:
        from config.database import create_tables
        create_tables()
        print("Database tables created successfully")
    except Exception as e:
        print(f"Error setting up database: {e}")
        return False

    return True


def setup_vector_store():
    """Initialize the vector store"""
    print("Setting up vector store...")

    try:
        from services.vector_store import vector_store
        # The vector store is initialized when imported, so just verify it works
        count = vector_store.get_embedding_count()
        print(f"Vector store connected successfully, current embeddings: {count}")
    except Exception as e:
        print(f"Error setting up vector store: {e}")
        return False

    return True


def index_book_content():
    """Index the existing book content"""
    print("Indexing book content...")

    try:
        from sqlalchemy.orm import sessionmaker
        from config.database import engine, get_db
        from services.document_processor import document_processor

        # Create a database session
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()

        try:
            indexed_count = document_processor.index_book_content(db)
            print(f"Successfully indexed {indexed_count} documents from book content")
        finally:
            db.close()
    except Exception as e:
        print(f"Error indexing book content: {e}")
        return False

    return True


def main():
    """Main setup function"""
    print("Setting up Physical AI & Humanoid Robotics RAG Chatbot...")

    # Create directories
    create_directories()

    # Install dependencies
    try:
        install_dependencies()
    except Exception as e:
        print(f"Failed to install dependencies: {e}")
        return False

    # Setup database
    if not setup_database():
        print("Failed to setup database")
        return False

    # Setup vector store
    if not setup_vector_store():
        print("Failed to setup vector store")
        return False

    # Index book content
    if not index_book_content():
        print("Failed to index book content")
        return False

    print("\nSetup completed successfully!")
    print("To start the server, run: uvicorn main:app --reload")
    print("API documentation will be available at: http://localhost:8000/docs")

    return True


if __name__ == "__main__":
    success = main()
    if not success:
        print("\nSetup failed. Please check the error messages above.")
        sys.exit(1)