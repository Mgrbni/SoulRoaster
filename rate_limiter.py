
"""
GPT Usage Rate Limiter for Mongo Tom Bot
Prevents users from overusing OpenAI API and manages costs
"""

import time
import logging
from typing import Dict, List

logger = logging.getLogger(__name__)

class GPTRateLimiter:
    def __init__(self, max_requests: int = 5, window_seconds: int = 3600):
        """
        Initialize GPT rate limiter
        
        Args:
            max_requests: Number of GPT responses allowed per user per time window
            window_seconds: Time window in seconds (default: 1 hour)
        """
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.user_gpt_usage: Dict[str, List[float]] = {}
        
        logger.info(f"GPT Rate Limiter initialized: {max_requests} requests per {window_seconds/3600:.1f} hours")
    
    def can_use_gpt(self, user_id: str) -> bool:
        """
        Check if user can make a GPT request
        
        Args:
            user_id: User's telegram ID as string
            
        Returns:
            True if user can make request, False if rate limited
        """
        now = time.time()
        history = self.user_gpt_usage.get(user_id, [])
        
        # Keep only requests within the time window
        history = [t for t in history if now - t < self.window_seconds]
        
        if len(history) < self.max_requests:
            history.append(now)
            self.user_gpt_usage[user_id] = history
            logger.debug(f"GPT request allowed for user {user_id}. Usage: {len(history)}/{self.max_requests}")
            return True
        
        logger.info(f"GPT request denied for user {user_id}. Rate limit exceeded: {len(history)}/{self.max_requests}")
        return False
    
    def get_user_usage(self, user_id: str) -> Dict:
        """Get current usage stats for a user"""
        now = time.time()
        history = self.user_gpt_usage.get(user_id, [])
        
        # Keep only requests within the time window
        recent_history = [t for t in history if now - t < self.window_seconds]
        
        # Calculate time until reset
        if recent_history:
            oldest_request = min(recent_history)
            time_until_reset = max(0, self.window_seconds - (now - oldest_request))
        else:
            time_until_reset = 0
        
        return {
            'requests_used': len(recent_history),
            'requests_remaining': max(0, self.max_requests - len(recent_history)),
            'max_requests': self.max_requests,
            'window_hours': self.window_seconds / 3600,
            'time_until_reset_minutes': time_until_reset / 60
        }
    
    def reset_user_usage(self, user_id: str):
        """Reset usage for a specific user (admin function)"""
        if user_id in self.user_gpt_usage:
            del self.user_gpt_usage[user_id]
            logger.info(f"Reset GPT usage for user {user_id}")
    
    def cleanup_old_entries(self):
        """Clean up old entries to prevent memory bloat"""
        now = time.time()
        users_to_clean = []
        
        for user_id, history in self.user_gpt_usage.items():
            # Keep only requests within the time window
            recent_history = [t for t in history if now - t < self.window_seconds]
            
            if recent_history:
                self.user_gpt_usage[user_id] = recent_history
            else:
                users_to_clean.append(user_id)
        
        # Remove users with no recent activity
        for user_id in users_to_clean:
            del self.user_gpt_usage[user_id]
        
        if users_to_clean:
            logger.debug(f"Cleaned up {len(users_to_clean)} inactive users from rate limiter")
