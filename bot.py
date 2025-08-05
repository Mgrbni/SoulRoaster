"""
Mongo Tom Telegram Bot Implementation
Handles all Telegram bot interactions and message routing
"""

import logging
import time
from collections import defaultdict
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from roast_generator import RoastGenerator

class MongoTomBot:
    def __init__(self, telegram_token: str, openai_api_key: str):
        """Initialize Mongo Tom bot with API tokens"""
        self.telegram_token = telegram_token
        self.roast_generator = RoastGenerator(openai_api_key)
        self.logger = logging.getLogger(__name__)
        
        # Rate limiting: track user message timestamps
        self.user_last_message = defaultdict(float)
        self.rate_limit_seconds = 5  # Minimum 5 seconds between roasts per user
        
        # Initialize the application
        self.application = Application.builder().token(telegram_token).build()
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Set up command and message handlers"""
        # Command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("roast", self.roast_command))
        
        # Message handler for all text messages
        self.application.add_handler(
            MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message)
        )
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        if not update.message:
            return
            
        welcome_message = (
            "💀 Well, well, fucking well... Look what piece of shit just crawled into my domain! 💀\n\n"
            "I'm **Mongo Tom**, the most savage roast master on this godforsaken platform. "
            "Every time you send me a message, I'll absolutely demolish you with brutal roasts "
            "that'll make you question every life decision that led you to this moment.\n\n"
            "Ready to get fucking destroyed? Send me anything and watch me tear you apart! 🔥\n\n"
            "Commands:\n"
            "• /start - See this message\n"
            "• /help - Get help (spoiler: I'll just insult you more)\n"
            "• /roast - Get instantly destroyed\n"
            "• Just send any message - Get brutally roasted!"
        )
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        if not update.message:
            return
            
        help_message = (
            "🤔 Need help? That's your first fucking mistake, dipshit.\n\n"
            "Here's how this works, you absolute moron:\n"
            "1. You send me a message\n"
            "2. I brutally destroy your soul\n"
            "3. You cry like the pathetic loser you are\n"
            "4. Repeat until you learn your place\n\n"
            "It's not rocket science, but then again, you probably can't even "
            "tie your own shoes without fucking it up. 🤡\n\n"
            "Commands:\n"
            "• /start - Introduction to your nightmare\n"
            "• /roast - Get instantly wrecked\n"
            "• Send any message - Auto-destruction mode"
        )
        await update.message.reply_text(help_message)
    
    async def roast_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /roast command - instant roast"""
        if not update.effective_user or not update.message:
            return
            
        user_id = update.effective_user.id
        
        # Check rate limiting
        if not self._check_rate_limit(user_id):
            await update.message.reply_text(
                "Slow the fuck down, you impatient piece of shit! Even I need a moment "
                "to craft the perfect destruction. Try again in a few seconds, dipshit. ⏰"
            )
            return
        
        await self._send_roast(update, "demanded a roast")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle all incoming text messages with roasts"""
        if not update.effective_user or not update.message or not update.message.text:
            return
            
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Check rate limiting
        if not self._check_rate_limit(user_id):
            await update.message.reply_text(
                "Hold your fucking horses! I'm still recovering from absolutely destroying you last time. "
                "Give me a moment to reload my arsenal of insults, you impatient asshole. 🔄"
            )
            return
        
        await self._send_roast(update, message_text)
    
    def _check_rate_limit(self, user_id: int) -> bool:
        """Check if user is within rate limits"""
        current_time = time.time()
        last_message_time = self.user_last_message[user_id]
        
        if current_time - last_message_time < self.rate_limit_seconds:
            return False
        
        self.user_last_message[user_id] = current_time
        return True
    
    async def _send_roast(self, update: Update, user_message: str):
        """Generate and send a roast to the user"""
        if not update.message or not update.effective_user:
            return
            
        try:
            # Show typing indicator
            await update.message.chat.send_action(action="typing")
            
            # Get user info for personalization
            user = update.effective_user
            username = user.username or user.first_name or "Anonymous"
            
            # Generate roast
            roast = await self.roast_generator.generate_roast(user_message, username)
            
            # Send the roast
            await update.message.reply_text(roast)
            
        except Exception as e:
            self.logger.error(f"Error generating roast: {e}")
            
            # Send a backup roast in case of API failure
            backup_roasts = [
                "Even my AI is broken from trying to process your fucking stupidity. Congratulations, you broke technology! 🤖💥",
                "My roast generator just filed a complaint with HR about having to deal with your dumbass.",
                "Error 404: Brain cells not found. Your message broke my sanity.",
                "I tried to roast you, but my AI got confused and started questioning existence instead.",
                "System overload! Your message was so fucking stupid it crashed my creativity module and made me weep for humanity."
            ]
            
            import random
            backup_roast = random.choice(backup_roasts)
            await update.message.reply_text(backup_roast)
    
    def run(self):
        """Start the bot using polling"""
        self.logger.info("Mongo Tom is warming up his roasting skills...")
        
        try:
            # Start polling for updates
            self.application.run_polling(
                allowed_updates=Update.ALL_TYPES,
                drop_pending_updates=True
            )
        except Exception as e:
            self.logger.error(f"Bot encountered an error: {e}")
            raise
