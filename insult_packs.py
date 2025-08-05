"""
Custom insult packs and multilingual support
Manages different insult styles and languages for personalized roasting
"""

import random
import json
import os
from typing import Dict, List, Optional

class InsultPackManager:
    def __init__(self):
        self.insult_packs = self._load_insult_packs()
        self.languages = self._load_language_packs()
    
    def _load_insult_packs(self) -> Dict:
        """Load different insult pack themes"""
        return {
            "savage": {
                "name": "Savage Mode",
                "description": "Maximum brutality with creative profanity",
                "personality_traits": [
                    "absolutely ruthless and merciless",
                    "uses creative and cutting insults",
                    "maximum profanity and explicit language",
                    "shows zero empathy or restraint",
                    "delivers crushing psychological damage"
                ],
                "templates": [
                    "You absolute fucking disaster, {username}! {context}",
                    "Holy shit, {username}, you're a walking catastrophe! {context}",
                    "What the fuck is wrong with you, {username}? {context}",
                    "Congratulations {username}, you've reached new levels of pathetic! {context}"
                ],
                "escalation_triggers": ["fuck", "shit", "pathetic", "disaster", "catastrophe"]
            },
            
            "corporate": {
                "name": "Corporate Asshole",
                "description": "Professional-sounding insults with corporate buzzwords",
                "personality_traits": [
                    "speaks in corporate jargon while being brutal",
                    "uses business metaphors for personal attacks",
                    "maintains professional tone while devastating",
                    "treats life like a performance review"
                ],
                "templates": [
                    "{username}, your performance metrics are fucking abysmal! {context}",
                    "I'm afraid {username} is not meeting our basic competency standards. {context}",
                    "{username}, you're failing to deliver on even the most basic human functions. {context}",
                    "Let me provide some feedback, {username}: you're a complete operational failure. {context}"
                ],
                "escalation_triggers": ["performance", "metrics", "standards", "deliverables"]
            },
            
            "gamer": {
                "name": "Toxic Gamer",
                "description": "Gaming-focused insults with gamer terminology",
                "personality_traits": [
                    "uses gaming terminology for insults",
                    "treats real life like a game you're losing",
                    "references gaming fails and noob behavior",
                    "extremely competitive and hostile"
                ],
                "templates": [
                    "{username}, you're such a fucking noob at life! {context}",
                    "Git gud, {username}! You're playing life on easy mode and still failing! {context}",
                    "{username} is definitely a bottom-tier player in the game of existence. {context}",
                    "LMAO {username}, you got pwned by your own incompetence! {context}"
                ],
                "escalation_triggers": ["noob", "pwned", "fail", "scrub", "trash"]
            },
            
            "academic": {
                "name": "Disappointed Professor",
                "description": "Intellectual insults with academic condescension",
                "personality_traits": [
                    "speaks with academic superiority",
                    "uses intellectual references for insults",
                    "disappointed in your mental capacity",
                    "treats you like a failing student"
                ],
                "templates": [
                    "{username}, your cognitive abilities are frankly fucking disappointing. {context}",
                    "I'm afraid {username} demonstrates a profound lack of intellectual rigor. {context}",
                    "{username}, you're exhibiting textbook symptoms of complete mental inadequacy. {context}",
                    "The empirical evidence suggests, {username}, that you're an absolute moron. {context}"
                ],
                "escalation_triggers": ["cognitive", "intellectual", "evidence", "analysis"]
            },
            
            "chef": {
                "name": "Gordon Ramsay Mode",
                "description": "Kitchen nightmare style roasting with food metaphors",
                "personality_traits": [
                    "uses cooking and food metaphors",
                    "extremely passionate and explosive",
                    "compares everything to kitchen disasters",
                    "perfectionist standards applied to life"
                ],
                "templates": [
                    "{username}, you're more burnt than a fucking overcooked steak! {context}",
                    "Raw, fucking raw! That's what your life skills are, {username}! {context}",
                    "{username}, you're a complete recipe for disaster! {context}",
                    "This is a fucking nightmare, {username}! You've ruined everything! {context}"
                ],
                "escalation_triggers": ["raw", "burnt", "disaster", "nightmare", "ruined"]
            }
        }
    
    def _load_language_packs(self) -> Dict:
        """Load different language support"""
        return {
            "en": {
                "name": "English",
                "basic_insults": [
                    "fucking moron", "absolute disaster", "complete failure", "pathetic loser",
                    "worthless piece of shit", "disappointing waste of space", "incompetent fool"
                ],
                "escalation_words": [
                    "catastrophic", "abysmal", "deplorable", "atrocious", "appalling"
                ],
                "profanity": ["fuck", "shit", "damn", "hell", "crap", "ass", "bitch"]
            },
            
            "es": {
                "name": "Spanish",
                "basic_insults": [
                    "pinche pendejo", "idiota total", "desastre completo", "fracaso absoluto",
                    "pedazo de mierda", "inútil de mierda", "imbécil completo"
                ],
                "escalation_words": [
                    "catastrófico", "deplorable", "patético", "lamentable", "horrible"
                ],
                "profanity": ["mierda", "joder", "carajo", "coño", "puto", "pendejo"]
            },
            
            "fr": {
                "name": "French",
                "basic_insults": [
                    "putain d'idiot", "désastre complet", "échec total", "connard fini",
                    "merde humaine", "déchet absolu", "crétin complet"
                ],
                "escalation_words": [
                    "catastrophique", "déplorable", "pathétique", "lamentable", "atroce"
                ],
                "profanity": ["merde", "putain", "connard", "salaud", "bordel"]
            },
            
            "de": {
                "name": "German",
                "basic_insults": [
                    "verdammter Idiot", "komplettes Desaster", "totaler Versager", "absoluter Vollidiot",
                    "Scheißhaufen", "nutzloser Dreck", "kompletter Trottel"
                ],
                "escalation_words": [
                    "katastrophal", "erbärmlich", "jämmerlich", "grauenhaft", "furchtbar"
                ],
                "profanity": ["scheiße", "verdammt", "fuck", "mist", "dreck"]
            }
        }
    
    def get_insult_pack(self, pack_name: str) -> Optional[Dict]:
        """Get a specific insult pack"""
        return self.insult_packs.get(pack_name.lower())
    
    def get_available_packs(self) -> List[str]:
        """Get list of available insult pack names"""
        return list(self.insult_packs.keys())
    
    def get_language_pack(self, language_code: str) -> Optional[Dict]:
        """Get a specific language pack"""
        return self.languages.get(language_code.lower())
    
    def get_available_languages(self) -> List[str]:
        """Get list of available language codes"""
        return list(self.languages.keys())
    
    def generate_custom_roast_prompt(self, 
                                   pack_name: str, 
                                   language: str, 
                                   username: str, 
                                   context: str) -> str:
        """Generate a roast prompt using specific pack and language"""
        
        # Get insult pack
        pack = self.get_insult_pack(pack_name)
        if not pack:
            pack = self.insult_packs["savage"]  # Default fallback
        
        # Get language pack
        lang = self.get_language_pack(language)
        if not lang:
            lang = self.languages["en"]  # Default to English
        
        # Build enhanced prompt
        personality = " ".join(pack["personality_traits"])
        template = random.choice(pack["templates"])
        
        # Add language-specific elements
        profanity = ", ".join(lang["profanity"][:3])
        escalation = random.choice(lang["escalation_words"])
        
        prompt = f"""You are Mongo Tom using the '{pack['name']}' roasting style. 
        
Your personality: {personality}
        
Language: {lang['name']} ({language})
Available profanity: {profanity}
Escalation level: {escalation}

Roast {username} about: {context}

Style template: {template}

Be brutal, use the specified language elements, and stay in the {pack['name']} character.
If language is not English, include some native insults but keep it understandable.
Maximum cruelty and creativity expected."""
        
        return prompt
    
    def get_pack_description(self, pack_name: str) -> str:
        """Get description of an insult pack"""
        pack = self.get_insult_pack(pack_name)
        if pack:
            return f"**{pack['name']}**: {pack['description']}"
        return "Pack not found"
    
    def get_random_escalation_word(self, language: str = "en") -> str:
        """Get a random escalation word for the language"""
        lang = self.get_language_pack(language)
        if lang and lang.get("escalation_words"):
            return random.choice(lang["escalation_words"])
        return "catastrophic"  # English fallback
    
    def get_random_profanity(self, language: str = "en") -> str:
        """Get random profanity for the language"""
        lang = self.get_language_pack(language)
        if lang and lang.get("profanity"):
            return random.choice(lang["profanity"])
        return "fuck"  # English fallback
    
    def mix_languages(self, primary_lang: str, secondary_lang: str, ratio: float = 0.7) -> Dict:
        """Mix two languages for bilingual roasting"""
        primary = self.get_language_pack(primary_lang)
        secondary = self.get_language_pack(secondary_lang)
        
        if not primary:
            primary = self.languages["en"]
        if not secondary:
            secondary = self.languages["en"]
        
        # Mix insults based on ratio
        mixed_insults = []
        primary_count = int(len(primary["basic_insults"]) * ratio)
        secondary_count = len(primary["basic_insults"]) - primary_count
        
        mixed_insults.extend(random.sample(primary["basic_insults"], min(primary_count, len(primary["basic_insults"]))))
        mixed_insults.extend(random.sample(secondary["basic_insults"], min(secondary_count, len(secondary["basic_insults"]))))
        
        return {
            "name": f"{primary['name']} + {secondary['name']}",
            "basic_insults": mixed_insults,
            "escalation_words": primary["escalation_words"] + secondary["escalation_words"],
            "profanity": primary["profanity"] + secondary["profanity"]
        }
    
    def create_user_custom_pack(self, user_id: str, pack_data: Dict) -> bool:
        """Create a custom pack for a specific user"""
        try:
            # Validate pack data
            required_fields = ["name", "description", "personality_traits", "templates"]
            if not all(field in pack_data for field in required_fields):
                return False
            
            # Save to user-specific file (in a real implementation)
            # For now, just add to memory
            pack_id = f"user_{user_id}_{pack_data['name'].lower().replace(' ', '_')}"
            self.insult_packs[pack_id] = pack_data
            
            return True
            
        except Exception as e:
            print(f"Error creating custom pack: {e}")
            return False
    
    def get_pack_stats(self, pack_name: str) -> Dict:
        """Get statistics about an insult pack"""
        pack = self.get_insult_pack(pack_name)
        if not pack:
            return {}
        
        return {
            "name": pack["name"],
            "template_count": len(pack.get("templates", [])),
            "trigger_count": len(pack.get("escalation_triggers", [])),
            "brutality_level": len(pack.get("personality_traits", [])),
            "description": pack.get("description", "No description")
        }