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
        welcome_message = (
            "🔥 Well, well, well... Look who just crawled into my domain! 🔥\n\n"
            "I'm **Mongo Tom**, your friendly neighborhood roast master. "
            "Every time you send me a message, I'll deliver a fresh, piping hot roast "
            "that'll make you question your life choices.\n\n"
            "Ready to get roasted? Just send me literally anything and watch the magic happen! 🎭\n\n"
            "Commands:\n"
            "• /start - See this message\n"
            "• /help - Get help (spoiler: I won't be helpful)\n"
            "• /roast - Get an instant roast\n"
            "• Just send any message - Get roasted automatically!"
        )
        await update.message.reply_text(welcome_message, parse_mode='Markdown')
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_message = (
            "🤔 Need help? That's your first mistake.\n\n"
            "Here's how this works, genius:\n"
            "1. You send me a message\n"
            "2. I roast you mercilessly\n"
            "3. You cry a little (optional but recommended)\n"
            "4. Repeat\n\n"
            "It's not rocket science, but then again, you probably think "
            "cereal is a soup, so maybe it is for you. 🥣\n\n"
            "Commands:\n"
            "• /start - Introduction\n"
            "• /roast - Instant roast\n"
            "• Send any message - Auto-roast mode"
        )
        await update.message.reply_text(help_message)
    
    async def roast_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /roast command - instant roast"""
        user_id = update.effective_user.id
        
        # Check rate limiting
        if not self._check_rate_limit(user_id):
            await update.message.reply_text(
                "Whoa there, speed demon! Even I need a moment to craft the perfect roast. "
                "Try again in a few seconds. ⏰"
            )
            return
        
        await self._send_roast(update, "demanded a roast")
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle all incoming text messages with roasts"""
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Check rate limiting
        if not self._check_rate_limit(user_id):
            await update.message.reply_text(
                "Hold your horses! I'm still recovering from roasting you last time. "
                "Give me a moment to reload my verbal ammunition. 🔄"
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
                "Even my AI is broken from trying to process your message. Congratulations! 🤖💥",
                "My roast generator just filed a complaint with HR about having to deal with you.",
                "Error 404: Roast not found. Your message broke my brain.",
                "I tried to roast you, but my AI got confused and started crying instead.",
                "System overload! Your message was so questionable it crashed my creativity module."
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
