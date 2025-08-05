"""
Media handler for memes, GIFs, and text-to-speech
Handles multimedia content for enhanced roasting experience
"""

import os
import random
import logging
import aiohttp
import asyncio
from typing import Optional, List
import tempfile
from io import BytesIO
import json

logger = logging.getLogger(__name__)

class MediaHandler:
    def __init__(self):
        self.giphy_api_key = os.getenv('GIPHY_API_KEY')
        self.tenor_api_key = os.getenv('TENOR_API_KEY')
        
        # Static meme/GIF URLs for roasting (fallback if no API keys)
        self.static_roast_gifs = [
            "https://media.giphy.com/media/xT9IgHCTfp8CRshfQk/giphy.gif",  # "Disappointed"
            "https://media.giphy.com/media/XeLcgh8gT8o0F5SQ8i/giphy.gif",  # "Facepalm"
            "https://media.giphy.com/media/26BRrSvJUa0crqw4E/giphy.gif",   # "Eye roll"
            "https://media.giphy.com/media/STfLOU6iRBRunMciZX/giphy.gif",  # "Trash"
            "https://media.giphy.com/media/26tnjjQQRqPbwDxdK/giphy.gif",   # "Pathetic"
            "https://media.giphy.com/media/3oz8xLd9DJq2l2VFtu/giphy.gif",  # "Failure"
        ]
        
        self.roast_reaction_gifs = [
            "https://media.giphy.com/media/WrxoaVPiq0cG4/giphy.gif",      # "Burn"
            "https://media.giphy.com/media/iiQSTrHtDIgnw9YtlA/giphy.gif", # "Savage"
            "https://media.giphy.com/media/Aff4ryYiacUO4/giphy.gif",      # "Destroyed"
            "https://media.giphy.com/media/26BRBKqUiq586bRVm/giphy.gif",   # "Roasted"
        ]
        
        # TTS settings
        self.tts_enabled = True
        
    async def get_roast_gif(self, roast_context: str = "roast") -> Optional[str]:
        """Get a GIF that matches the roasting context"""
        try:
            # Try Giphy first if API key available
            if self.giphy_api_key:
                gif_url = await self._get_giphy_gif(roast_context)
                if gif_url:
                    return gif_url
            
            # Try Tenor if available
            if self.tenor_api_key:
                gif_url = await self._get_tenor_gif(roast_context)
                if gif_url:
                    return gif_url
            
            # Fallback to static GIFs
            return random.choice(self.static_roast_gifs)
            
        except Exception as e:
            logger.error(f"Error getting roast GIF: {e}")
            return random.choice(self.static_roast_gifs)
    
    async def get_reaction_gif(self, reaction_type: str = "burn") -> Optional[str]:
        """Get a reaction GIF for after delivering a roast"""
        try:
            search_terms = {
                "burn": ["burn", "fire", "savage", "destroyed"],
                "shock": ["shocked", "surprised", "wow", "damn"],
                "laugh": ["evil laugh", "laughing", "haha", "lol"],
                "facepalm": ["facepalm", "disappointed", "sigh", "pathetic"]
            }
            
            terms = search_terms.get(reaction_type, ["roasted", "burn"])
            search_term = random.choice(terms)
            
            if self.giphy_api_key:
                gif_url = await self._get_giphy_gif(search_term)
                if gif_url:
                    return gif_url
            
            if self.tenor_api_key:
                gif_url = await self._get_tenor_gif(search_term)
                if gif_url:
                    return gif_url
            
            return random.choice(self.roast_reaction_gifs)
            
        except Exception as e:
            logger.error(f"Error getting reaction GIF: {e}")
            return random.choice(self.roast_reaction_gifs)
    
    async def _get_giphy_gif(self, search_term: str) -> Optional[str]:
        """Get GIF from Giphy API"""
        try:
            url = f"https://api.giphy.com/v1/gifs/search"
            params = {
                'api_key': self.giphy_api_key,
                'q': search_term,
                'limit': 20,
                'rating': 'R'  # Allow more edgy content
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        gifs = data.get('data', [])
                        if gifs:
                            selected_gif = random.choice(gifs)
                            return selected_gif['images']['original']['url']
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching from Giphy: {e}")
            return None
    
    async def _get_tenor_gif(self, search_term: str) -> Optional[str]:
        """Get GIF from Tenor API"""
        try:
            url = f"https://tenor.googleapis.com/v2/search"
            params = {
                'key': self.tenor_api_key,
                'q': search_term,
                'limit': 20,
                'contentfilter': 'medium'
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        gifs = data.get('results', [])
                        if gifs:
                            selected_gif = random.choice(gifs)
                            return selected_gif['media_formats']['gif']['url']
            
            return None
            
        except Exception as e:
            logger.error(f"Error fetching from Tenor: {e}")
            return None
    
    async def generate_tts_audio(self, text: str, voice: str = "savage") -> Optional[BytesIO]:
        """Generate text-to-speech audio for roasts"""
        if not self.tts_enabled:
            return None
        
        try:
            # Use OpenAI TTS if available
            openai_key = os.getenv('OPENAI_API_KEY')
            if openai_key:
                return await self._generate_openai_tts(text, voice)
            
            # Fallback to other TTS services or local generation
            return await self._generate_fallback_tts(text)
            
        except Exception as e:
            logger.error(f"Error generating TTS: {e}")
            return None
    
    async def _generate_openai_tts(self, text: str, voice: str) -> Optional[BytesIO]:
        """Generate TTS using OpenAI's API"""
        try:
            from openai import OpenAI
            client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            
            # Map voice types to OpenAI voices
            voice_mapping = {
                "savage": "onyx",    # Deep, authoritative
                "sarcastic": "nova", # Clear, expressive
                "brutal": "fable",   # Dramatic
                "default": "alloy"   # Balanced
            }
            
            selected_voice = voice_mapping.get(voice, "alloy")
            
            response = client.audio.speech.create(
                model="tts-1-hd",
                voice=selected_voice,
                input=text[:500],  # Limit length
                speed=1.1  # Slightly faster for more aggressive delivery
            )
            
            # Convert to BytesIO
            audio_buffer = BytesIO()
            for chunk in response.iter_bytes():
                audio_buffer.write(chunk)
            audio_buffer.seek(0)
            
            return audio_buffer
            
        except Exception as e:
            logger.error(f"Error with OpenAI TTS: {e}")
            return None
    
    async def _generate_fallback_tts(self, text: str) -> Optional[BytesIO]:
        """Fallback TTS generation (placeholder for now)"""
        # Could implement gTTS, Azure TTS, or other services here
        logger.info("TTS fallback not implemented yet")
        return None
    
    def get_random_meme_image(self) -> str:
        """Get a random meme image URL"""
        meme_images = [
            "https://i.imgflip.com/30b1gx.jpg",  # Disappointed cricket fan
            "https://i.imgflip.com/1bij.jpg",    # Scumbag Steve
            "https://i.imgflip.com/2cp1.jpg",    # Disaster Girl
            "https://i.imgflip.com/26am.jpg",    # Skeptical Kid
            "https://i.imgflip.com/5c7lwq.jpg",  # Drake pointing
        ]
        
        return random.choice(meme_images)
    
    async def create_roast_package(self, roast_text: str, context: str = "general") -> dict:
        """Create a complete media package for a roast"""
        package = {
            'text': roast_text,
            'gif': None,
            'reaction_gif': None,
            'audio': None,
            'meme': None
        }
        
        try:
            # Get appropriate GIF based on context
            if context in ['failure', 'disappointment', 'pathetic']:
                package['gif'] = await self.get_roast_gif("disappointed")
            elif context in ['savage', 'brutal', 'destroyed']:
                package['gif'] = await self.get_roast_gif("savage")
            else:
                package['gif'] = await self.get_roast_gif("roast")
            
            # Get reaction GIF
            package['reaction_gif'] = await self.get_reaction_gif("burn")
            
            # Generate TTS audio
            package['audio'] = await self.generate_tts_audio(roast_text, "savage")
            
            # Sometimes add a meme for extra impact
            if random.random() < 0.3:  # 30% chance
                package['meme'] = self.get_random_meme_image()
            
            return package
            
        except Exception as e:
            logger.error(f"Error creating roast package: {e}")
            return package
    
    async def send_media_roast(self, bot, chat_id: str, roast_package: dict):
        """Send a complete media roast package"""
        try:
            # Send the main roast text
            await bot.send_message(chat_id=chat_id, text=roast_package['text'])
            
            # Send GIF if available
            if roast_package.get('gif'):
                await bot.send_animation(
                    chat_id=chat_id,
                    animation=roast_package['gif'],
                    caption="💀 GET REKT! 💀"
                )
            
            # Send audio if available
            if roast_package.get('audio'):
                await bot.send_voice(
                    chat_id=chat_id,
                    voice=roast_package['audio'],
                    caption="🔊 Listen to your shame! 🔊"
                )
            
            # Send reaction GIF after a brief delay
            if roast_package.get('reaction_gif'):
                await asyncio.sleep(2)
                await bot.send_animation(
                    chat_id=chat_id,
                    animation=roast_package['reaction_gif']
                )
            
        except Exception as e:
            logger.error(f"Error sending media roast: {e}")
            # Fallback to just text
            await bot.send_message(chat_id=chat_id, text=roast_package['text'])