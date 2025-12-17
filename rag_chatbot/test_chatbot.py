import asyncio
import requests
import json
from datetime import datetime


def test_chatbot_api():
    """
    Test the RAG chatbot API endpoints
    """
    base_url = "http://localhost:8000/api/v1"

    print("Testing RAG Chatbot API...")

    # Test 1: Health check
    print("\n1. Testing health endpoint...")
    try:
        response = requests.get(f"{base_url}/chat/health")
        if response.status_code == 200:
            print("✓ Health check passed")
        else:
            print(f"✗ Health check failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Health check error: {e}")

    # Test 2: Chat query
    print("\n2. Testing chat query endpoint...")
    try:
        chat_payload = {
            "message": "What is inverse kinematics in robotics?",
            "max_tokens": 300,
            "temperature": 0.7
        }

        response = requests.post(
            f"{base_url}/chat/query",
            json=chat_payload,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✓ Chat query successful")
            print(f"  Response: {result['response'][:100]}...")
            print(f"  Sources: {result.get('sources', [])}")
        else:
            print(f"✗ Chat query failed: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"✗ Chat query error: {e}")

    # Test 3: Get stats
    print("\n3. Testing stats endpoint...")
    try:
        response = requests.get(f"{base_url}/chat/stats")
        if response.status_code == 200:
            stats = response.json()
            print(f"✓ Stats retrieval successful")
            print(f"  Documents: {stats.get('documents_count', 0)}")
            print(f"  Chunks: {stats.get('chunks_count', 0)}")
            print(f"  Embeddings: {stats.get('embeddings_count', 0)}")
        else:
            print(f"✗ Stats retrieval failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Stats retrieval error: {e}")

    # Test 4: List documents
    print("\n4. Testing documents endpoint...")
    try:
        response = requests.get(f"{base_url}/documents/")
        if response.status_code == 200:
            docs = response.json()
            print(f"✓ Documents listing successful")
            print(f"  Found {len(docs.get('documents', []))} documents")
        else:
            print(f"✗ Documents listing failed: {response.status_code}")
    except Exception as e:
        print(f"✗ Documents listing error: {e}")


def test_document_indexing():
    """
    Test document indexing functionality
    """
    base_url = "http://localhost:8000/api/v1"

    print("\n5. Testing document indexing...")
    try:
        # Index a sample document
        doc_payload = {
            "source": "test_doc",
            "title": "Test Document",
            "content": "This is a test document about robotics. Robotics is an interdisciplinary branch of engineering and science that includes mechanical engineering, electrical engineering, computer science, and others."
        }

        response = requests.post(
            f"{base_url}/chat/index-document",
            json=doc_payload,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            result = response.json()
            print(f"✓ Document indexing successful")
            print(f"  Document ID: {result.get('document_id')}")
        else:
            print(f"✗ Document indexing failed: {response.status_code}, {response.text}")
    except Exception as e:
        print(f"✗ Document indexing error: {e}")


def run_comprehensive_test():
    """
    Run comprehensive tests for the RAG chatbot
    """
    print("=" * 60)
    print("RAG CHATBOT COMPREHENSIVE TEST")
    print("=" * 60)

    start_time = datetime.now()

    test_chatbot_api()
    test_document_indexing()

    end_time = datetime.now()
    duration = end_time - start_time

    print(f"\nTest completed in {duration.total_seconds():.2f} seconds")
    print("=" * 60)


if __name__ == "__main__":
    run_comprehensive_test()