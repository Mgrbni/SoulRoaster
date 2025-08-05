"""
Roast Generator using OpenAI GPT-4o
Handles all OpenAI API interactions for generating creative roasts
"""

import logging
import random
from openai import OpenAI
import asyncio
from typing import Optional

class RoastGenerator:
    def __init__(self, api_key: str):
        """Initialize the roast generator with OpenAI API key"""
        self.client = OpenAI(api_key=api_key)
        self.logger = logging.getLogger(__name__)
        
        # Mongo Tom's personality traits for consistent character
        self.personality_traits = [
            "sarcastic and witty",
            "brutally honest but playful",
            "uses clever wordplay and puns",
            "references pop culture and internet memes",
            "has a slight obsession with food metaphors",
            "pretends to be disappointed in humanity",
            "uses emojis strategically for maximum impact"
        ]
    
    async def generate_roast(self, user_message: str, username: str) -> str:
        """Generate a creative roast based on user message and username"""
        try:
            # Run the OpenAI API call in a thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            roast = await loop.run_in_executor(None, self._generate_roast_sync, user_message, username)
            return roast
            
        except Exception as e:
            self.logger.error(f"Error generating roast: {e}")
            # Return a fallback roast
            return self._get_fallback_roast()
    
    def _generate_roast_sync(self, user_message: str, username: str) -> str:
        """Synchronous roast generation for thread pool execution"""
        # Create a dynamic prompt based on the user's message
        prompt = self._create_roast_prompt(user_message, username)
        
        try:
            # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
            # do not change this unless explicitly requested by the user
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are Mongo Tom, a witty and sarcastic Telegram bot who specializes "
                            "in creative, playful roasts. Your personality is: sarcastic but not mean-spirited, "
                            "clever with wordplay, uses pop culture references, loves food metaphors, "
                            "and strategically uses emojis. Keep roasts entertaining and creative, "
                            "never genuinely hurtful or offensive. Always stay in character as Mongo Tom. "
                            "Keep responses under 200 characters when possible, but prioritize wit over brevity."
                        )
                    },
                    {
                        "role": "user", 
                        "content": prompt
                    }
                ],
                max_tokens=150,
                temperature=0.9,  # High creativity for varied roasts
                presence_penalty=0.6,  # Encourage diverse vocabulary
                frequency_penalty=0.3   # Reduce repetition
            )
            
            roast = response.choices[0].message.content.strip() if response.choices[0].message.content else "My creativity module malfunctioned. Consider it a mercy! 🤖"
            
            # Add some Mongo Tom flair if the response seems too generic
            if len(roast) < 50 or not any(emoji in roast for emoji in ['🔥', '😏', '💀', '🤡', '🎭']):
                roast = self._add_mongo_tom_flair(roast)
            
            return roast
            
        except Exception as e:
            self.logger.error(f"OpenAI API error: {e}")
            raise
    
    def _create_roast_prompt(self, user_message: str, username: str) -> str:
        """Create a personalized prompt for roast generation"""
        # Analyze the message for roast opportunities
        message_context = ""
        
        if len(user_message) < 3:
            message_context = "This person sent an extremely short message"
        elif user_message.isupper():
            message_context = "This person is SHOUTING for some reason"
        elif "?" in user_message:
            message_context = "This person asked a question"
        elif "!" in user_message:
            message_context = "This person seems excited or emphatic"
        elif user_message.isdigit():
            message_context = "This person just sent a number"
        else:
            message_context = f"This person said: '{user_message[:100]}'"
        
        prompt = (
            f"Roast someone named '{username}' who just sent this message. "
            f"Context: {message_context}. "
            f"Be creative, witty, and playful but not genuinely mean. "
            f"Use clever wordplay, pop culture references, or food metaphors. "
            f"Keep it entertaining and in the style of Mongo Tom - "
            f"a sarcastic but lovable roast bot."
        )
        
        return prompt
    
    def _add_mongo_tom_flair(self, roast: str) -> str:
        """Add Mongo Tom's signature style to generic roasts"""
        flair_additions = [
            " 🔥",
            " 😏",
            " *chef's kiss* 💀",
            " Mongo Tom has spoken! 🎭",
            " *drops mic* 🎤",
            " Boom, roasted! 💥"
        ]
        
        if not roast.endswith(('.', '!', '?')):
            roast += random.choice(flair_additions)
        else:
            roast += " " + random.choice(flair_additions)
        
        return roast
    
    def _get_fallback_roast(self) -> str:
        """Return a fallback roast when API fails"""
        fallback_roasts = [
            "My AI is having a moment, but honestly, that's still more intelligent than your last message! 🤖",
            "Error 404: Creativity not found. Unlike your ability to disappoint me, which is always available! 💻",
            "My roast generator is buffering... much like your brain when you sent that message! ⏳",
            "Technical difficulties aside, at least my code works better than your logic! 🔧",
            "Even when I'm broken, I'm still more put-together than whatever you just sent me! 🛠️",
            "System error: Cannot compute a roast worse than your message already roasted itself! 🔥",
            "My API is down, but don't worry - your standards are still lower! 📉",
            "Connection timeout... unlike my patience for your questionable life choices! ⏰"
        ]
        
        return random.choice(fallback_roasts)
