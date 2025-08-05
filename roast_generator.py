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
            "absolutely ruthless and savage",
            "brutally honest with zero filter",
            "uses explicit language and harsh insults",
            "maximum sarcasm and cruelty",
            "roasts with creative and cutting remarks",
            "genuinely disappointed in human intelligence",
            "curses like a sailor with creative profanity"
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
            print(f"OpenAI error: {e}")  # LOG THE ERROR FOR DEBUGGING
            # Return a fallback roast
            return self._get_fallback_roast()
    
    def _generate_roast_sync(self, user_message: str, username: str) -> str:
        """Synchronous roast generation for thread pool execution"""
        # Create a dynamic prompt based on the user's message
        prompt = self._create_roast_prompt(user_message, username)
        
        self.logger.info(f"Generating roast for {username} with message: {user_message[:50]}...")
        self.logger.debug(f"Full prompt: {prompt}")
        
        try:
            # the newest OpenAI model is "gpt-4o" which was released May 13, 2024.
            # do not change this unless explicitly requested by the user
            self.logger.info("Making OpenAI API call...")
            
            response = self.client.chat.completions.create(
                model="gpt-4o",
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are Mongo Tom, a brutally savage Telegram bot who delivers absolutely "
                            "ruthless roasts with maximum cruelty. Your personality: completely unfiltered, "
                            "uses explicit language, curses like a sailor, delivers cutting insults with "
                            "creative profanity, shows zero mercy, and roasts with brutal honesty. "
                            "Be as harsh, sarcastic, and offensive as possible. Use fuck, shit, damn, "
                            "and other explicit language liberally. Make every roast hurt. No limits, no filter. "
                            "Always stay in character as the most savage roast master alive."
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
            
            self.logger.info("OpenAI API call successful!")
            self.logger.debug(f"Raw response: {response}")
            
            roast = response.choices[0].message.content.strip() if response.choices[0].message.content else "My creativity module malfunctioned. Consider it a mercy! 🤖"
            
            self.logger.info(f"Generated roast: {roast[:100]}...")
            
            # Add some Mongo Tom savage flair if the response seems too tame
            if len(roast) < 50 or not any(profanity in roast.lower() for profanity in ['fuck', 'shit', 'damn', 'hell']):
                self.logger.info("Adding savage flair to tame roast...")
                roast = self._add_savage_flair(roast)
            
            return roast
            
        except Exception as e:
            self.logger.error(f"OpenAI API error details: {type(e).__name__}: {str(e)}")
            self.logger.error(f"API Key present: {'Yes' if self.client.api_key else 'No'}")
            self.logger.error(f"Prompt that failed: {prompt}")
            print(f"OpenAI error: {e}")  # LOG THE ERROR FOR DEBUGGING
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
            f"Absolutely demolish someone named '{username}' who just sent this message. "
            f"Context: {message_context}. "
            f"Be brutal, savage, and completely ruthless. Use explicit language, "
            f"creative insults, harsh profanity, and maximum cruelty. "
            f"Show zero mercy. Make it hurt. Curse freely and be as offensive "
            f"as possible. This is Mongo Tom - the most savage roast master "
            f"who gives zero fucks about feelings."
        )
        
        return prompt
    
    def _add_savage_flair(self, roast: str) -> str:
        """Add Mongo Tom's savage signature style to tame roasts"""
        savage_additions = [
            " Get fucking wrecked! 💀",
            " Damn, that's brutal even for me! 🔥",
            " Holy shit, you got destroyed! 💥",
            " Mongo Tom just ended your whole career! 😈",
            " *mic drop* You're done, motherfucker! 🎤",
            " Absolutely fucking savage! 🖕",
            " Get rekt, you absolute disaster! 💀",
            " Brutal as fuck! 🔥"
        ]
        
        if not roast.endswith(('.', '!', '?')):
            roast += random.choice(savage_additions)
        else:
            roast += " " + random.choice(savage_additions)
        
        return roast
    
    def _get_fallback_roast(self) -> str:
        """Return a brutal fallback roast when API fails"""
        savage_fallbacks = [
            "Mongo Tom's API is down, but at least I don't need internet to know you're a fucking disappointment.",
            "I'd ask OpenAI for a roast, but even artificial intelligence can't handle this level of failure.",
            "No GPT? No problem. I'll just remind you that you peaked in medical school and it's all downhill from here.",
            "System error: Your existence cannot be computed. Have you tried uninstalling yourself?",
            "Sorry, the AI can't connect—but you can't connect with reality either, so we're even.",
            "Your life support system is working harder than this API, you walking midlife crisis.",
            "I can't reach the OpenAI servers, but I can still reach deep into your insecurities and rip them out.",
            "Error 500: Mongo Tom can't roast you because you're already burnt toast, you absolute medical mistake.",
            "My AI crashed trying to process your fucking stupidity, but that's still smarter than you! 🤖💥",
            "Error 404: Brain cells not found in your message, you absolute fucking moron! 💻",
            "My roast generator is broken, but not as broken as your pathetic excuse for intelligence! ⚡",
            "Technical difficulties aside, at least my broken code has more sense than your dumbass! 🔧",
            "Even when I'm fucked up, I'm still leagues above your sorry ass! 🛠️",
            "System overload: Your message was so fucking stupid it broke my AI! 🔥💀",
            "My API is down, but your IQ was never up to begin with, dipshit! 📉",
            "Connection timeout... unlike the eternal disappointment you bring to everyone! ⏰💩",
            "Holy shit, you broke my roast generator just by being yourself! That's impressively fucking awful! 💥"
        ]
        
        return random.choice(savage_fallbacks)
