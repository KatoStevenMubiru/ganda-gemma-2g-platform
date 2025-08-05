import requests
import json
import time
from typing import Dict, Any, Optional
from flask import current_app

class AIService:
    """
    Ganda-Gemma AI integration with 2G-specific optimizations
    
    This service handles:
    1. Prompt engineering for different domains
    2. Response formatting for character limits
    3. Error handling and fallbacks
    4. Context management for conversations
    """
    
    def __init__(self):
        self.response_cache = {}
        self.cache_ttl = 3600  # 1 hour cache
    
    def generate_response(self, 
                         prompt: str, 
                         context: Optional[str] = None,
                         service_type: str = 'general',
                         language: str = 'luganda',
                         max_length: int = 160) -> Dict[str, Any]:
        """
        Generate AI response optimized for 2G constraints
        
        Args:
            prompt: User's question or input
            context: Previous conversation for continuity
            service_type: 'agricultural', 'health', 'education', or 'general'
            language: 'luganda' or 'english'
            max_length: Maximum response length (SMS=160, USSD=140)
        
        Returns:
            Dict with 'success', 'response', and metadata
        """
        
        # Check cache first
        cache_key = f"{service_type}:{language}:{hash(prompt)}"
        cached_response = self._get_cached_response(cache_key)
        if cached_response:
            return cached_response
        
        # Build specialized prompt
        full_prompt = self._build_prompt(prompt, context, service_type, language, max_length)
        
        # Prepare API request
        api_url = current_app.config.get('GANDA_GEMMA_URL')
        api_key = current_app.config.get('GANDA_GEMMA_API_KEY')
        
        if not api_url:
            return self._fallback_response(language, 'no_api_url')
        
        headers = {
            'Content-Type': 'application/json'
        }
        
        if api_key:
            headers['Authorization'] = f'Bearer {api_key}'
        
        # Check if using Ollama API (localhost:11434)
        if 'localhost:11434' in api_url:
            payload = {
                'model': 'llama3.2:1b',  # Fallback model for now
                'prompt': full_prompt,
                'stream': False,
                'options': {
                    'temperature': 0.7,
                    'num_predict': max_length * 2
                }
            }
        else:
            # Standard API format
            payload = {
                'prompt': full_prompt,
                'max_tokens': max_length * 2,  # Buffer for formatting
                'temperature': 0.7,
                'language': language
            }
        
        start_time = time.time()
        
        try:
            response = requests.post(
                api_url,
                headers=headers,
                json=payload,
                timeout=30  # Critical: Don't wait longer than USSD timeout
            )
            response.raise_for_status()
            
            result = response.json()
            
            # Handle Ollama API response format
            if 'localhost:11434' in api_url:
                ai_response = result.get('response', '')
            else:
                # Standard API format
                ai_response = result.get('response', result.get('text', result.get('generated_text', '')))
            
            if not ai_response:
                return self._fallback_response(language, 'empty_response')
            
            # Format response for 2G constraints
            formatted_response = self._format_for_2g(ai_response, max_length)
            
            # Calculate processing time
            processing_time = time.time() - start_time
            
            # Prepare success result
            success_result = {
                'success': True,
                'response': formatted_response,
                'raw_response': ai_response,
                'tokens_used': result.get('tokens_used', 0),
                'processing_time': processing_time
            }
            
            # Cache successful responses
            self._cache_response(cache_key, success_result)
            
            return success_result
            
        except requests.exceptions.Timeout:
            return self._fallback_response(language, 'timeout')
        except requests.exceptions.RequestException as e:
            current_app.logger.error(f"AI API error: {str(e)}")
            return self._fallback_response(language, 'api_error')
        except Exception as e:
            current_app.logger.error(f"Unexpected AI service error: {str(e)}")
            return self._fallback_response(language, 'unexpected_error')
    
    def _build_prompt(self, prompt: str, context: str, service_type: str, language: str, max_length: int) -> str:
        """
        Build domain-specific prompts with constraints
        """
        
        system_prompts = {
            'agricultural': {
                'luganda': f"""Oli mubuulizi w'ebyobulimi mu Uganda. Ddamu ebibuuzo by'abalimi mu Luganda.
Kozesa ebigambo ebyamangu era ebitegeekeka. Ddamu mu ngeri empimpi (wansi wa makkaluuni {max_length}).
Wa okweddiwa ku bicweka by'emmere, okugguddwaamu, okusuubiza, n'obulwadde bw'ebibala n'ebisolo.
Kukulakulana: Teeka amagezi ag'obulwadde bw'ebimera, emmere, n'embeera y'obudde.""",
                
                'english': f"""You are an agricultural advisor in Uganda. Answer farming questions in English.
Use simple, clear language. Answer briefly (under {max_length} characters).
Focus on crop care, harvesting, storage, and plant/animal diseases.
Include practical advice about plant diseases, nutrition, and weather conditions."""
            },
            
            'health': {
                'luganda': f"""Oli mubuulizi w'ebyobulamu mu Uganda. Ddamu ebibuuzo by'obulamu mu Luganda.
Kozesa ebigambo ebyamangu era ebitegeekeka. Ddamu mu ngeri empimpi (wansi wa makkaluuni {max_length}).
Weefiire ku buwanguzi bw'obulwadde, ddagala, eby'obulamu n'okukyusa empisa.
MUKULU: Buli ddamu liteekwa okumalirira n'okukakasa nti 'Genda ewa musawo' olw'obukwakkulaizo.""",
                
                'english': f"""You are a health advisor in Uganda. Answer health questions in English.
Use simple, clear language. Answer briefly (under {max_length} characters).
Focus on disease prevention, medication, health tips and lifestyle changes.
IMPORTANT: Every answer must end with 'See a doctor' for professional confirmation."""
            },
            
            'education': {
                'luganda': f"""Oli mubuulizi w'ebyenjigiriza mu Uganda. Yamba abayizi okumanya ebisomo mu Luganda.
Kozesa ebigambo ebyamangu era ebitegeekeka. Ddamu mu ngeri empimpi (wansi wa makkaluuni {max_length}).
Weefiire ku masomo ga bulijjo, obutebenkevu, n'okusoma n'okuwandiika.
Kozesa ebyokulabirako ebimangu n'enkola ez'okuyigiriza ezirungi.""",
                
                'english': f"""You are an education advisor in Uganda. Help students learn subjects in English.
Use simple, clear language. Answer briefly (under {max_length} characters).
Focus on basic subjects, mathematics, reading and writing.
Use simple examples and good teaching methods."""
            }
        }
        
        # Default to agricultural if service type not found
        service_prompts = system_prompts.get(service_type, system_prompts['agricultural'])
        system_prompt = service_prompts.get(language, service_prompts['english'])
        
        # Add conversation context if available
        if context:
            full_prompt = f"{system_prompt}\n\nOkwogera okwaggwaawo:\n{context}\n\nEkibuuzo ekipya: {prompt}"
        else:
            full_prompt = f"{system_prompt}\n\nEkibuuzo: {prompt}"
        
        return full_prompt
    
    def _format_for_2g(self, response: str, max_length: int) -> str:
        """
        Format AI response for 2G character constraints
        """
        # Remove extra whitespace and normalize
        response = ' '.join(response.split())
        
        # If response already fits, return as-is
        if len(response) <= max_length:
            return response
        
        # Try to cut at sentence boundary
        sentences = response.split('. ')
        formatted = ""
        
        for sentence in sentences:
            potential_addition = sentence + '. '
            if len(formatted + potential_addition) <= max_length - 3:  # Reserve space for ellipsis
                formatted += potential_addition
            else:
                break
        
        # If we got at least one complete sentence, use it
        if formatted.strip():
            return formatted.strip()
        
        # Otherwise, truncate at word boundary with ellipsis
        words = response.split()
        formatted = ""
        
        for word in words:
            if len(formatted + word + ' ...') <= max_length:
                formatted += word + ' '
            else:
                break
        
        return formatted.strip() + '...' if formatted else response[:max_length-3] + '...'
    
    def _get_cached_response(self, cache_key: str) -> Optional[Dict[str, Any]]:
        """Check cache for common responses"""
        cached = self.response_cache.get(cache_key)
        if cached and cached['expires'] > time.time():
            return cached['response']
        return None
    
    def _cache_response(self, cache_key: str, response: Dict[str, Any]):
        """Cache successful responses"""
        self.response_cache[cache_key] = {
            'response': response,
            'expires': time.time() + self.cache_ttl
        }
    
    def _fallback_response(self, language: str, error_type: str) -> Dict[str, Any]:
        """Generate fallback responses for errors"""
        
        fallback_messages = {
            'luganda': {
                'timeout': 'Ensonga, ekiseera kikwatiddwa. Webale oggezeko.',
                'api_error': 'Waliwo ensobi. Webale oggezeko.',
                'no_api_url': 'Empeereza teriwo. Webale oggezeko.',
                'empty_response': 'Sirina kirabira kya kikomo. Webale oggezeko.',
                'unexpected_error': 'Waliwo ensobi etasuubirwa. Webale oggezeko.'
            },
            'english': {
                'timeout': 'Sorry, timeout occurred. Please try again.',
                'api_error': 'An error occurred. Please try again.',
                'no_api_url': 'Service unavailable. Please try again.',
                'empty_response': 'No response generated. Please try again.',
                'unexpected_error': 'Unexpected error. Please try again.'
            }
        }
        
        lang_messages = fallback_messages.get(language, fallback_messages['english'])
        message = lang_messages.get(error_type, lang_messages['unexpected_error'])
        
        return {
            'success': False,
            'response': message,
            'error': error_type
        }