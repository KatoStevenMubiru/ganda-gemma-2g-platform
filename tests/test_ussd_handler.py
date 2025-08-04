import unittest
from unittest.mock import Mock, patch, MagicMock
from app.handlers.ussd_handler import USSDHandler

class TestUSSDHandler(unittest.TestCase):
    """Test USSD navigation and state management"""
    
    def setUp(self):
        """Setup test fixtures"""
        self.handler = USSDHandler()
        self.sample_session = {
            'session_id': 'test_session_123',
            'phone_number': '+256701234567',
            'service_type': 'main',
            'language': 'luganda'
        }
    
    @patch('app.handlers.ussd_handler.SessionManager')
    @patch('app.handlers.ussd_handler.current_app')
    def test_initial_menu_display(self, mock_app, mock_session_manager_class):
        """Test that initial USSD request shows main menu"""
        # Mock Flask app and Redis
        mock_app.redis = Mock()
        mock_app.logger = Mock()
        
        # Mock session manager
        mock_session_manager = Mock()
        mock_session_manager_class.return_value = mock_session_manager
        mock_session_manager.get_session.return_value = None
        mock_session_manager.create_session.return_value = Mock(to_dict=Mock(return_value=self.sample_session))
        mock_session_manager.extend_session.return_value = True
        
        response = self.handler.handle_request(
            session_id='new_session',
            phone_number='+256701234567',
            text=''  # Empty text = initial request
        )
        
        self.assertIn('CON Karibu ku Ganda-Gemma!', response)
        self.assertIn('1. Obulimi', response)
        self.assertIn('2. Obulamu', response)
        self.assertIn('3. Ebyenjigiriza', response)
    
    @patch('app.handlers.ussd_handler.SessionManager')
    @patch('app.handlers.ussd_handler.current_app')
    def test_agricultural_service_selection(self, mock_app, mock_session_manager_class):
        """Test navigation to agricultural service"""
        # Mock Flask app
        mock_app.redis = Mock()
        mock_app.logger = Mock()
        
        # Mock session manager
        mock_session_manager = Mock()
        mock_session_manager_class.return_value = mock_session_manager
        
        # Mock session data
        mock_session_data = Mock()
        mock_session_data.to_dict.return_value = self.sample_session
        mock_session_manager.get_session.return_value = mock_session_data
        mock_session_manager.extend_session.return_value = True
        mock_session_manager.update_session.return_value = True
        
        response = self.handler.handle_request(
            session_id='test_session_123',
            phone_number='+256701234567',
            text='1'  # Select agriculture
        )
        
        self.assertIn('obulimi', response.lower())
        self.assertIn('CON', response)  # Should continue session
    
    @patch('app.handlers.ussd_handler.SessionManager')
    @patch('app.handlers.ussd_handler.current_app')
    def test_session_timeout_handling(self, mock_app, mock_session_manager_class):
        """Test graceful handling of expired sessions"""
        # Mock Flask app
        mock_app.redis = Mock()
        mock_app.logger = Mock()
        
        # Mock session manager
        mock_session_manager = Mock()
        mock_session_manager_class.return_value = mock_session_manager
        mock_session_manager.get_session.return_value = None  # Simulate expired session
        mock_session_manager.create_session.return_value = Mock(to_dict=Mock(return_value=self.sample_session))
        mock_session_manager.extend_session.return_value = True
        
        response = self.handler.handle_request(
            session_id='expired_session',
            phone_number='+256701234567',
            text='1*2*3'  # Deep navigation on expired session
        )
        
        # Should create new session and show main menu
        self.assertIn('CON Karibu ku Ganda-Gemma!', response)
    
    def test_input_parsing(self):
        """Test USSD input parsing"""
        # Test initial request
        initial = self.handler._parse_input('')
        self.assertEqual(initial['type'], 'initial')
        self.assertEqual(initial['depth'], 0)
        
        # Test single selection
        single = self.handler._parse_input('1')
        self.assertEqual(single['type'], 'navigation')
        self.assertEqual(single['depth'], 1)
        self.assertEqual(single['current_input'], '1')
        
        # Test deep navigation
        deep = self.handler._parse_input('1*2*help')
        self.assertEqual(deep['type'], 'navigation')
        self.assertEqual(deep['depth'], 3)
        self.assertEqual(deep['current_input'], 'help')
    
    @patch('app.handlers.ussd_handler.SessionManager')
    @patch('app.handlers.ussd_handler.current_app')  
    def test_custom_question_handling(self, mock_app, mock_session_manager_class):
        """Test handling of custom agricultural questions"""
        # Mock Flask app
        mock_app.redis = Mock()
        mock_app.logger = Mock()
        
        # Mock session manager
        mock_session_manager = Mock()
        mock_session_manager_class.return_value = mock_session_manager
        
        # Mock session data
        mock_session_data = Mock()
        mock_session_data.to_dict.return_value = {**self.sample_session, 'service_type': 'agricultural'}
        mock_session_manager.get_session.return_value = mock_session_data
        mock_session_manager.extend_session.return_value = True
        mock_session_manager.add_to_conversation.return_value = True
        
        # Mock agricultural service response
        with patch.object(self.handler.agricultural_service, 'handle_custom_question') as mock_handle:
            mock_handle.return_value = "END Test agricultural response"
            
            response = self.handler.handle_request(
                session_id='test_session_123',
                phone_number='+256701234567',
                text='1*6*What crops should I plant?'  # Agricultural custom question
            )
            
            mock_handle.assert_called_once()
            self.assertIn('END', response)
    
    def test_response_formatting(self):
        """Test USSD response formatting for character limits"""
        long_response = "This is a very long USSD response that exceeds the normal character limit for USSD displays and needs to be truncated properly"
        
        formatted = self.handler._format_response(long_response, 140)
        
        self.assertLessEqual(len(formatted), 140)
        if len(long_response) > 140:
            self.assertNotEqual(formatted, long_response)
    
    def test_input_validation(self):
        """Test input validation for security"""
        # Valid inputs
        self.assertTrue(self.handler._validate_input(''))
        self.assertTrue(self.handler._validate_input('1*2*3'))
        self.assertTrue(self.handler._validate_input('Valid question?'))
        
        # Invalid inputs
        self.assertFalse(self.handler._validate_input('x' * 501))  # Too long
        self.assertFalse(self.handler._validate_input('<script>alert("xss")</script>'))  # XSS attempt
    
    @patch('app.handlers.ussd_handler.SessionManager')
    @patch('app.handlers.ussd_handler.current_app')
    def test_error_handling(self, mock_app, mock_session_manager_class):
        """Test error handling in USSD requests"""
        # Mock Flask app
        mock_app.redis = Mock()
        mock_app.logger = Mock()
        
        # Mock session manager to raise exception
        mock_session_manager = Mock()
        mock_session_manager_class.return_value = mock_session_manager
        mock_session_manager.get_session.side_effect = Exception("Test error")
        
        response = self.handler.handle_request(
            session_id='error_session',
            phone_number='+256701234567',
            text='1'
        )
        
        self.assertIn('END', response)
        self.assertIn('ensobi', response.lower())  # Luganda error message

if __name__ == '__main__':
    unittest.main()