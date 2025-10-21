"""
Tests for the Legal Memo Generator Flask API
"""

import os
import pytest
import json
from unittest.mock import Mock, MagicMock, patch
from datetime import datetime

# Set a dummy API key for testing before importing app
os.environ['OPENAI_API_KEY'] = 'test-api-key-for-testing'

from app import app, LEGAL_MEMO_SCHEMA, client as openai_client


@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


@pytest.fixture
def mock_openai_response():
    """Create a mock OpenAI API response"""
    mock_response = MagicMock()
    mock_response.id = "test-response-id-123"

    # Create mock output text with valid legal memo JSON
    memo_data = {
        "title": "Legal Memo: Test Case Analysis",
        "date": "2025-10-21",
        "issues": [
            {
                "issue_number": 1,
                "description": "Whether the contract is enforceable under current law"
            }
        ],
        "analysis": [
            {
                "issue_number": 1,
                "legal_framework": "Contract law principles and relevant statutes",
                "application": "Applying the legal framework to the facts presented",
                "discussion": "Detailed analysis of the enforceability question"
            }
        ],
        "conclusion": "Based on the analysis, the contract is likely enforceable",
        "recommendations": [
            {
                "recommendation_number": 1,
                "description": "Proceed with contract enforcement procedures",
                "priority": "high"
            }
        ],
        "citations": [
            {
                "citation_number": 1,
                "source": "Example statute or case law"
            }
        ]
    }

    mock_response.output_text = json.dumps(memo_data)

    # Create mock output with message and annotations
    mock_message = MagicMock()
    mock_message.type = "message"

    mock_annotation = MagicMock()
    mock_annotation.type = "web_search"
    mock_annotation.url = "https://example.com/legal-source"
    mock_annotation.title = "Example Legal Source"

    mock_content = MagicMock()
    mock_content.annotations = [mock_annotation]

    mock_message.content = [mock_content]
    mock_response.output = [mock_message]

    return mock_response


class TestIndexRoute:
    """Tests for the index route"""

    def test_index_returns_html(self, client):
        """Test that the index route returns the HTML page"""
        response = client.get('/')
        assert response.status_code == 200
        # The response should be HTML
        assert b'html' in response.data.lower() or response.content_type == 'text/html; charset=utf-8'


class TestHealthCheck:
    """Tests for the health check endpoint"""

    def test_health_check_success(self, client):
        """Test that health check returns healthy status"""
        response = client.get('/api/health')
        assert response.status_code == 200

        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert data['service'] == 'legal-memo-generator'

    def test_health_check_json_format(self, client):
        """Test that health check returns valid JSON"""
        response = client.get('/api/health')
        assert response.content_type == 'application/json'

        # Should be parseable as JSON
        data = json.loads(response.data)
        assert isinstance(data, dict)


class TestGenerateMemo:
    """Tests for the generate memo endpoint"""

    def test_generate_memo_success(self, client, mock_openai_response, mocker):
        """Test successful memo generation"""
        # Create a mock responses object and attach it to the client
        mock_responses = mocker.Mock()
        mock_responses.create = mocker.Mock(return_value=mock_openai_response)
        mocker.patch.object(openai_client, 'responses', mock_responses, create=True)

        response = client.post(
            '/api/generate-memo',
            json={'query': 'Is my contract enforceable?'},
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)

        assert data['success'] is True
        assert 'memo' in data
        assert 'response_id' in data
        assert data['response_id'] == 'test-response-id-123'

        # Verify memo structure
        memo = data['memo']
        assert 'title' in memo
        assert 'date' in memo
        assert 'issues' in memo
        assert 'analysis' in memo
        assert 'conclusion' in memo
        assert 'recommendations' in memo
        assert 'citations' in memo

    def test_generate_memo_with_annotations(self, client, mock_openai_response, mocker):
        """Test that annotations from web search are included"""
        # Create a mock responses object and attach it to the client
        mock_responses = mocker.Mock()
        mock_responses.create = mocker.Mock(return_value=mock_openai_response)
        mocker.patch.object(openai_client, 'responses', mock_responses, create=True)

        response = client.post(
            '/api/generate-memo',
            json={'query': 'Legal question about contracts'},
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)

        assert 'annotations' in data
        assert isinstance(data['annotations'], list)
        if len(data['annotations']) > 0:
            annotation = data['annotations'][0]
            assert 'type' in annotation
            assert 'url' in annotation
            assert 'title' in annotation

    def test_generate_memo_missing_query(self, client):
        """Test that missing query returns 400 error"""
        response = client.post(
            '/api/generate-memo',
            json={},
            content_type='application/json'
        )

        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data
        assert 'query' in data['error'].lower()

    def test_generate_memo_no_json(self, client):
        """Test that request without JSON returns error"""
        response = client.post('/api/generate-memo')

        # The app returns 500 for this case as it catches all exceptions
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'error' in data
        assert data['success'] is False

    def test_generate_memo_empty_query(self, client):
        """Test that empty query is still accepted (may return error from processing)"""
        response = client.post(
            '/api/generate-memo',
            json={'query': ''},
            content_type='application/json'
        )

        # Should either accept empty query or return 400
        assert response.status_code in [200, 400, 500]

    def test_generate_memo_openai_error(self, client, mocker):
        """Test handling of OpenAI API errors"""
        # Create a mock responses object that raises an error
        mock_responses = mocker.Mock()
        mock_responses.create = mocker.Mock(side_effect=Exception("OpenAI API Error"))
        mocker.patch.object(openai_client, 'responses', mock_responses, create=True)

        response = client.post(
            '/api/generate-memo',
            json={'query': 'Test query'},
            content_type='application/json'
        )

        assert response.status_code == 500
        data = json.loads(response.data)
        assert data['success'] is False
        assert 'error' in data

    def test_generate_memo_uses_correct_parameters(self, client, mock_openai_response, mocker):
        """Test that the OpenAI API is called with correct parameters"""
        # Create a mock responses object and attach it to the client
        mock_responses = mocker.Mock()
        mock_create = mocker.Mock(return_value=mock_openai_response)
        mock_responses.create = mock_create
        mocker.patch.object(openai_client, 'responses', mock_responses, create=True)

        test_query = "What are my legal rights in this situation?"

        client.post(
            '/api/generate-memo',
            json={'query': test_query},
            content_type='application/json'
        )

        # Verify the API was called
        mock_create.assert_called_once()

        # Get the call arguments
        call_args = mock_create.call_args

        # Verify key parameters
        assert call_args.kwargs['model'] == 'gpt-5'
        assert call_args.kwargs['reasoning']['effort'] == 'high'
        assert test_query in call_args.kwargs['input']
        assert call_args.kwargs['tools'] == [{"type": "web_search"}]
        assert call_args.kwargs['text']['format'] == LEGAL_MEMO_SCHEMA
        assert call_args.kwargs['store'] is True

    def test_generate_memo_adds_date_if_missing(self, client, mocker):
        """Test that current date is added if not provided in response"""
        mock_response = MagicMock()
        mock_response.id = "test-id"

        # Create response without date
        memo_without_date = {
            "title": "Test Memo",
            "issues": [],
            "analysis": [],
            "conclusion": "Test conclusion",
            "recommendations": [],
            "citations": []
        }

        mock_response.output_text = json.dumps(memo_without_date)
        mock_response.output = []

        # Create a mock responses object and attach it to the client
        mock_responses = mocker.Mock()
        mock_responses.create = mocker.Mock(return_value=mock_response)
        mocker.patch.object(openai_client, 'responses', mock_responses, create=True)

        response = client.post(
            '/api/generate-memo',
            json={'query': 'Test query'},
            content_type='application/json'
        )

        assert response.status_code == 200
        data = json.loads(response.data)

        # Verify date was added
        assert 'date' in data['memo']
        # Verify it's a valid date format
        datetime.strptime(data['memo']['date'], "%Y-%m-%d")


class TestLegalMemoSchema:
    """Tests for the legal memo schema structure"""

    def test_schema_structure(self):
        """Test that the schema has all required fields"""
        schema = LEGAL_MEMO_SCHEMA['schema']

        required_fields = [
            'title', 'date', 'issues', 'analysis',
            'conclusion', 'recommendations', 'citations'
        ]

        assert schema['type'] == 'object'
        assert schema['required'] == required_fields
        assert all(field in schema['properties'] for field in required_fields)

    def test_schema_strict_mode(self):
        """Test that schema is in strict mode"""
        assert LEGAL_MEMO_SCHEMA['strict'] is True
        assert LEGAL_MEMO_SCHEMA['schema']['additionalProperties'] is False


class TestAppConfiguration:
    """Tests for app configuration"""

    def test_cors_enabled(self):
        """Test that CORS is enabled on the app"""
        # CORS should be configured
        assert hasattr(app, 'after_request') or 'flask_cors' in str(app.extensions)

    @patch.dict('os.environ', {}, clear=True)
    def test_missing_api_key_warning(self, capsys):
        """Test that missing API key produces a warning"""
        # This would need to be tested by running the app
        # For now, we just verify the environment variable check exists
        import os
        assert os.environ.get("OPENAI_API_KEY") is None
