from unittest.mock import Mock, patch

import pytest
import requests
from pydantic import ValidationError

from src.projects_client import get_project


class TestGetProject:

    @pytest.fixture
    def mock_project_response(self):
        return {
            "project_id": "test-project-123",
            "project_name": "Test Project",
            "description": "Test Description",
            "project_state": "active",
            "company_id": "company-456",
            "client_id": "client-123",
            "created_on": "2024-01-01T00:00:00",
            "location": "South Africa",
            "is_marked_for_deletion": False,
            "allocated_capacity": 100.0,
            "utilised_capacity": 50.0,
            "centroid": "-28.3442,21.5747",
            "requested_capacity": None
        }

    @patch('src.projects_client.requests.get')
    def test_get_project_success(self, mock_get, mock_project_response):
        with patch('src.projects_client.PROJECTS_HOST', 'api.example.com'), \
                patch('src.projects_client.PROJECTS_PORT', 8080), \
                patch('src.projects_client.settings.use_http', False):
            mock_response = Mock()
            mock_response.json.return_value = mock_project_response
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response

            result = get_project("test-project-123", "Bearer token123")

            mock_get.assert_called_once_with(
                "https://api.example.com/projects/test-project-123",
                params={'project_id': "test-project-123"},
                headers={'Authorization': "Bearer token123"}
            )
            assert result.project_id == "test-project-123"
            assert result.project_name == "Test Project"
            assert result.company_id == "company-456"

    @patch('src.projects_client.requests.get')
    def test_get_project_404_error(self, mock_get):
        with patch('src.projects_client.PROJECTS_HOST', 'api.example.com'), \
                patch('src.projects_client.PROJECTS_PORT', 8080), \
                patch('src.projects_client.settings.use_http', False):
            mock_response = Mock()
            mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("404 Not Found")
            mock_get.return_value = mock_response

            with pytest.raises(requests.exceptions.HTTPError):
                get_project("nonexistent-project", "Bearer token123")

    @patch('src.projects_client.requests.get')
    def test_get_project_500_error(self, mock_get):
        with patch('src.projects_client.PROJECTS_HOST', 'api.example.com'), \
                patch('src.projects_client.PROJECTS_PORT', 8080), \
                patch('src.projects_client.settings.use_http', False):
            mock_response = Mock()
            mock_response.raise_for_status.side_effect = requests.exceptions.HTTPError("500 Server Error")
            mock_get.return_value = mock_response

            with pytest.raises(requests.exceptions.HTTPError):
                get_project("test-project-123", "Bearer token123")

    @patch('src.projects_client.requests.get')
    def test_get_project_connection_error(self, mock_get):
        with patch('src.projects_client.PROJECTS_HOST', 'api.example.com'), \
                patch('src.projects_client.PROJECTS_PORT', 8080), \
                patch('src.projects_client.settings.use_http', False):
            mock_get.side_effect = requests.exceptions.ConnectionError("Connection failed")

            with pytest.raises(requests.exceptions.ConnectionError):
                get_project("test-project-123", "Bearer token123")

    @patch('src.projects_client.requests.get')
    def test_get_project_timeout(self, mock_get):
        with patch('src.projects_client.PROJECTS_HOST', 'api.example.com'), \
                patch('src.projects_client.PROJECTS_PORT', 8080), \
                patch('src.projects_client.settings.use_http', False):
            mock_get.side_effect = requests.exceptions.Timeout("Request timed out")

            with pytest.raises(requests.exceptions.Timeout):
                get_project("test-project-123", "Bearer token123")

    @patch('src.projects_client.requests.get')
    def test_get_project_invalid_response_format(self, mock_get):
        with patch('src.projects_client.PROJECTS_HOST', 'api.example.com'), \
                patch('src.projects_client.PROJECTS_PORT', 8080), \
                patch('src.projects_client.settings.use_http', False):
            mock_response = Mock()
            mock_response.json.return_value = {"invalid": "data structure"}
            mock_response.raise_for_status = Mock()
            mock_get.return_value = mock_response

            with pytest.raises(ValidationError):
                get_project("test-project-123", "Bearer token123")
