"""
Distraction detection system for Mongo Tom
Monitors user messages for signs of procrastination and distractions
"""

import re
import logging
from typing import List, Dict, Tuple, Optional
from datetime import datetime, timedelta
from models import get_db, ProductivityEvent, get_or_create_user

logger = logging.getLogger(__name__)

class DistractionDetector:
    def __init__(self):
        # Keywords that indicate distractions
        self.distraction_keywords = {
            'social_media': [
                'instagram', 'tiktok', 'twitter', 'facebook', 'snapchat', 'youtube',
                'reddit', 'linkedin', 'pinterest', 'discord', 'twitch'
            ],
            'entertainment': [
                'netflix', 'hulu', 'disney+', 'amazon prime', 'watching', 'movie',
                'tv show', 'series', 'anime', 'gaming', 'game', 'stream', 'streaming'
            ],
            'procrastination': [
                'later', 'tomorrow', 'postpone', 'delay', 'put off', 'wait',
                'maybe', 'eventually', 'someday', 'when i feel like it'
            ],
            'time_wasting': [
                'browsing', 'scrolling', 'random', 'pointless', 'mindless',
                'killing time', 'bored', 'nothing to do', 'wasting time'
            ],
            'shopping': [
                'amazon', 'shopping', 'buying', 'purchase', 'order', 'ebay',
                'aliexpress', 'wish', 'online store', 'cart'
            ],
            'food_distractions': [
                'snack', 'snacking', 'eating', 'hungry', 'food delivery',
                'ordering food', 'restaurant', 'takeout', 'doordash', 'ubereats'
            ]
        }
        
        # Productivity keywords (positive signals)
        self.productivity_keywords = {
            'work': [
                'working', 'coding', 'programming', 'developing', 'building',
                'creating', 'writing', 'studying', 'learning', 'reading'
            ],
            'tasks': [
                'task', 'todo', 'assignment', 'project', 'deadline', 'goal',
                'objective', 'mission', 'complete', 'finish', 'done'
            ],
            'focus': [
                'focused', 'concentrating', 'productive', 'efficient', 'progress',
                'achievement', 'accomplishment', 'success', 'breakthrough'
            ]
        }
        
        # Patterns for time-wasting behavior
        self.time_waste_patterns = [
            r'\b(?:spent|wasted|lost)\s+(?:\d+\s*)?(?:hours?|mins?|minutes?)\b',
            r'\bbeen\s+(?:scrolling|browsing|watching)\s+for\s+(?:\d+\s*)?(?:hours?|mins?)\b',
            r'\bjust\s+(?:scrolled|browsed|watched)\s+(?:for\s+)?(?:\d+\s*)?(?:hours?|mins?)\b'
        ]
        
        # Excuse patterns
        self.excuse_patterns = [
            r'\btoo\s+(?:tired|busy|stressed|overwhelmed)\b',
            r'\bnot\s+(?:motivated|inspired|in the mood)\b',
            r'\bwill\s+do\s+(?:it\s+)?(?:later|tomorrow|next week)\b',
            r'\bjust\s+(?:five|5)\s+more\s+minutes\b'
        ]
    
    def analyze_message(self, message: str, username: str, telegram_id: str) -> Dict[str, any]:
        """Analyze a message for distractions and productivity signals"""
        message_lower = message.lower()
        
        analysis = {
            'is_distraction': False,
            'distraction_type': None,
            'distraction_score': 0.0,
            'productivity_signals': [],
            'time_wasting_detected': False,
            'excuse_detected': False,
            'roast_worthy': False,
            'specific_triggers': []
        }
        
        # Check for distraction keywords
        for category, keywords in self.distraction_keywords.items():
            for keyword in keywords:
                if keyword in message_lower:
                    analysis['is_distraction'] = True
                    analysis['distraction_type'] = category
                    analysis['distraction_score'] += 1.0
                    analysis['specific_triggers'].append(keyword)
        
        # Check for time-wasting patterns
        for pattern in self.time_waste_patterns:
            if re.search(pattern, message_lower):
                analysis['time_wasting_detected'] = True
                analysis['distraction_score'] += 2.0
                analysis['roast_worthy'] = True
        
        # Check for excuse patterns
        for pattern in self.excuse_patterns:
            if re.search(pattern, message_lower):
                analysis['excuse_detected'] = True
                analysis['distraction_score'] += 1.5
                analysis['roast_worthy'] = True
        
        # Check for productivity signals (reduce distraction score)
        for category, keywords in self.productivity_keywords.items():
            for keyword in keywords:
                if keyword in message_lower:
                    analysis['productivity_signals'].append(keyword)
                    analysis['distraction_score'] -= 0.5
        
        # Determine if this is roast-worthy
        if analysis['distraction_score'] >= 2.0 or analysis['time_wasting_detected'] or analysis['excuse_detected']:
            analysis['roast_worthy'] = True
        
        # Record the event if significant
        if analysis['is_distraction'] or analysis['productivity_signals']:
            self._record_productivity_event(telegram_id, message, analysis)
        
        return analysis
    
    def _record_productivity_event(self, telegram_id: str, message: str, analysis: Dict):
        """Record productivity/distraction event in database"""
        try:
            db = get_db()
            user = get_or_create_user(telegram_id)
            
            event_type = 'distraction' if analysis['is_distraction'] else 'productivity_signal'
            points = -analysis['distraction_score'] if analysis['is_distraction'] else len(analysis['productivity_signals'])
            
            event = ProductivityEvent(
                user_telegram_id=telegram_id,
                event_type=event_type,
                description=message[:200],  # Truncate message
                points=points,
                metadata={
                    'distraction_type': analysis.get('distraction_type'),
                    'triggers': analysis.get('specific_triggers', []),
                    'time_wasting': analysis.get('time_wasting_detected', False),
                    'excuse_detected': analysis.get('excuse_detected', False)
                }
            )
            
            db.add(event)
            
            # Update user distraction count
            if analysis['is_distraction']:
                user.distraction_count += 1
                user.shame_score += analysis['distraction_score'] * 0.1
            else:
                user.win_score += len(analysis['productivity_signals']) * 0.1
            
            db.commit()
            db.close()
            
        except Exception as e:
            logger.error(f"Error recording productivity event: {e}")
    
    def generate_distraction_roast(self, analysis: Dict, username: str) -> str:
        """Generate a specific roast based on distraction analysis"""
        distraction_type = analysis.get('distraction_type', 'general')
        triggers = analysis.get('specific_triggers', [])
        
        roasts = {
            'social_media': [
                f"Oh look, {username} is scrolling through {', '.join(triggers[:2])} instead of being productive! What a fucking surprise! 📱💀",
                f"Let me guess, {username}, you're 'just checking' {triggers[0] if triggers else 'social media'} for 'five minutes'? Three hours later... 🙄",
                f"Social media addiction much, {username}? Your attention span is shorter than a TikTok video! 🤡",
            ],
            'entertainment': [
                f"Another Netflix binge, {username}? Your productivity is as dead as your motivation! 🍿💀",
                f"Watching {triggers[0] if triggers else 'shows'} again, {username}? That's not going to pay your bills, dipshit! 📺",
                f"Entertainment over accomplishment, classic {username} move! You're a walking procrastination meme! 🎭",
            ],
            'procrastination': [
                f"'Later' is {username}'s favorite word! News flash: later never fucking comes! ⏰💥",
                f"Postponing again, {username}? Your excuses are more creative than your actual work! 🎨💩",
                f"Tomorrow, tomorrow, always tomorrow with you, {username}! You're like a broken fucking record! 🔄",
            ],
            'shopping': [
                f"Shopping therapy, {username}? The only thing you need to buy is some goddamn self-discipline! 🛒💸",
                f"Adding to cart instead of adding value to your life, {username}? Priorities much? 🛍️🤦",
                f"Retail therapy won't fix your pathetic existence, {username}! Stop buying shit and start doing shit! 💳💀",
            ]
        }
        
        # Special roasts for time-wasting patterns
        if analysis.get('time_wasting_detected'):
            time_waste_roasts = [
                f"Hours wasted, {username}? Time is money and you're fucking broke in both! ⏳💸",
                f"Congratulations {username}, you just lost time you'll never get back! Hope it was worth it! ⌛💀",
                f"Time management skills: ERROR 404 NOT FOUND, {username}! 🕐🔍",
            ]
            roasts['time_wasting'] = time_waste_roasts
            distraction_type = 'time_wasting'
        
        # Special roasts for excuses
        if analysis.get('excuse_detected'):
            excuse_roasts = [
                f"More excuses from {username}! Your excuse game is stronger than your work ethic! 🏆💩",
                f"Tired? Busy? Stressed? Boo-fucking-hoo, {username}! Everyone is, but they still get shit done! 😭🔥",
                f"Excuse generator 3000 is malfunctioning again, {username}! Try productivity mode for once! 🤖⚡",
            ]
            roasts['excuses'] = excuse_roasts
            distraction_type = 'excuses'
        
        # Get appropriate roasts for the distraction type
        type_roasts = roasts.get(distraction_type, roasts['social_media'])
        
        import random
        return random.choice(type_roasts)
    
    def get_user_distraction_stats(self, telegram_id: str, days: int = 7) -> Dict:
        """Get user's distraction statistics"""
        try:
            db = get_db()
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            events = db.query(ProductivityEvent).filter(
                ProductivityEvent.user_telegram_id == telegram_id,
                ProductivityEvent.timestamp >= cutoff_date
            ).all()
            
            stats = {
                'total_distractions': 0,
                'distraction_types': {},
                'total_productivity_signals': 0,
                'time_wasting_incidents': 0,
                'excuse_count': 0,
                'productivity_score': 0.0,
                'worst_distraction_day': None,
                'best_productivity_day': None
            }
            
            daily_scores = {}
            
            for event in events:
                event_date = event.timestamp.date()
                
                if event.event_type == 'distraction':
                    stats['total_distractions'] += 1
                    
                    # Count distraction types
                    dist_type = event.metadata.get('distraction_type', 'unknown')
                    stats['distraction_types'][dist_type] = stats['distraction_types'].get(dist_type, 0) + 1
                    
                    # Check for time wasting
                    if event.metadata.get('time_wasting', False):
                        stats['time_wasting_incidents'] += 1
                    
                    # Check for excuses
                    if event.metadata.get('excuse_detected', False):
                        stats['excuse_count'] += 1
                    
                    # Daily score tracking
                    daily_scores[event_date] = daily_scores.get(event_date, 0) + event.points
                
                elif event.event_type == 'productivity_signal':
                    stats['total_productivity_signals'] += 1
                    daily_scores[event_date] = daily_scores.get(event_date, 0) + event.points
            
            # Calculate overall productivity score
            stats['productivity_score'] = sum(daily_scores.values())
            
            # Find worst and best days
            if daily_scores:
                worst_day = min(daily_scores, key=daily_scores.get)
                best_day = max(daily_scores, key=daily_scores.get)
                stats['worst_distraction_day'] = {
                    'date': worst_day.isoformat(),
                    'score': daily_scores[worst_day]
                }
                stats['best_productivity_day'] = {
                    'date': best_day.isoformat(),
                    'score': daily_scores[best_day]
                }
            
            db.close()
            return stats
            
        except Exception as e:
            logger.error(f"Error getting distraction stats: {e}")
            return {}
    
    def detect_inactivity_patterns(self, telegram_id: str) -> Dict:
        """Detect patterns in user inactivity"""
        try:
            db = get_db()
            user = get_or_create_user(telegram_id)
            
            # Calculate inactivity
            now = datetime.utcnow()
            inactive_duration = now - user.last_active
            
            patterns = {
                'inactive_hours': inactive_duration.total_seconds() / 3600,
                'inactivity_level': 'normal',
                'roast_worthy': False,
                'suggested_roast_type': None
            }
            
            if inactive_duration.total_seconds() > 14400:  # 4+ hours
                patterns['inactivity_level'] = 'concerning'
                patterns['roast_worthy'] = True
                patterns['suggested_roast_type'] = 'missing_in_action'
            elif inactive_duration.total_seconds() > 7200:  # 2+ hours
                patterns['inactivity_level'] = 'suspicious'
                patterns['roast_worthy'] = True
                patterns['suggested_roast_type'] = 'procrastination_check'
            
            db.close()
            return patterns
            
        except Exception as e:
            logger.error(f"Error detecting inactivity patterns: {e}")
            return {}