import unittest
from unittest.mock import Mock, patch, MagicMock
import requests
from app.services.ai_service import AIService

class TestAIService(unittest.TestCase):
    """Test AI service integration and response formatting"""
    
    def setUp(self):
        self.ai_service = AIService()
    
    @patch('requests.post')
    def test_successful_ai_response(self, mock_post):
        """Test successful AI API call and response formatting"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.json.return_value = {
            'response': 'Emmere z\'obulimi ezirungi zirimu: kasooli, ddobo, nakati. Bino bikulaakulana obulungi mu ttaka erimu obunnyogovu.',
            'tokens_used': 25
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        # Mock Flask app config
        with patch('app.services.ai_service.current_app') as mock_app:
            mock_app.config.get.side_effect = lambda key, default=None: {
                'GANDA_GEMMA_URL': 'http://test-api.com/generate',
                'GANDA_GEMMA_API_KEY': 'test-key'
            }.get(key, default)
            
            result = self.ai_service.generate_response(
                prompt="Mmere ki ezirungi okusimba?",
                service_type='agricultural',
                language='luganda',
                max_length=160
            )
        
        self.assertTrue(result['success'])
        self.assertLessEqual(len(result['response']), 160)
        self.assertIn('kasooli', result['response'])
        self.assertEqual(result['tokens_used'], 25)
    
    @patch('requests.post')
    def test_api_timeout_handling(self, mock_post):
        """Test graceful handling of API timeouts"""
        mock_post.side_effect = requests.exceptions.Timeout()
        
        with patch('app.services.ai_service.current_app') as mock_app:
            mock_app.config.get.side_effect = lambda key, default=None: {
                'GANDA_GEMMA_URL': 'http://test-api.com/generate'
            }.get(key, default)
            
            result = self.ai_service.generate_response(
                prompt="Test question",
                service_type='agricultural'
            )
        
        self.assertFalse(result['success'])
        self.assertEqual(result['error'], 'timeout')
        self.assertIsNotNone(result['response'])  # Should have fallback message
    
    def test_response_formatting_truncation(self):
        """Test response formatting for character limits"""
        long_response = "This is a very long response that exceeds the character limit. " * 10
        
        formatted = self.ai_service._format_for_2g(long_response, 160)
        
        self.assertLessEqual(len(formatted), 160)
        self.assertNotEqual(formatted, long_response)  # Should be truncated
        if formatted.endswith('...'):
            self.assertEqual(len(formatted), 160)  # Should use full available space
    
    def test_response_caching(self):
        """Test response caching functionality"""
        # First call should make API request
        with patch('requests.post') as mock_post:
            mock_response = Mock()
            mock_response.json.return_value = {
                'response': 'Test response',
                'tokens_used': 10
            }
            mock_response.raise_for_status.return_value = None
            mock_post.return_value = mock_response
            
            with patch('app.services.ai_service.current_app') as mock_app:
                mock_app.config.get.side_effect = lambda key, default=None: {
                    'GANDA_GEMMA_URL': 'http://test-api.com/generate'
                }.get(key, default)
                
                # First call
                result1 = self.ai_service.generate_response(
                    prompt="Test prompt",
                    service_type='agricultural'
                )
                
                # Second call with same parameters should use cache
                result2 = self.ai_service.generate_response(
                    prompt="Test prompt",
                    service_type='agricultural'
                )
        
        # API should only be called once
        self.assertEqual(mock_post.call_count, 1)
        self.assertEqual(result1['response'], result2['response'])
    
    def test_fallback_responses(self):
        """Test fallback responses for different error types"""
        # Test timeout fallback
        timeout_response = self.ai_service._fallback_response('luganda', 'timeout')
        self.assertFalse(timeout_response['success'])
        self.assertIn('ensonga', timeout_response['response'].lower())
        
        # Test English fallback
        english_response = self.ai_service._fallback_response('english', 'timeout')
        self.assertFalse(english_response['success'])
        self.assertIn('timeout', english_response['response'].lower())
    
    def test_prompt_building(self):
        """Test domain-specific prompt building"""
        # Test agricultural prompt
        agri_prompt = self.ai_service._build_prompt(
            "Test question", None, 'agricultural', 'luganda', 160
        )
        self.assertIn('obulimi', agri_prompt.lower())
        
        # Test health prompt
        health_prompt = self.ai_service._build_prompt(
            "Test question", None, 'health', 'luganda', 160
        )
        self.assertIn('obulamu', health_prompt.lower())
        
        # Test with context
        context_prompt = self.ai_service._build_prompt(
            "Follow up question", "Previous context", 'agricultural', 'luganda', 160
        )
        self.assertIn('Previous context', context_prompt)

if __name__ == '__main__':
    unittest.main()