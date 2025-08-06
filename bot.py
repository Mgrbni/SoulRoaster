"""
Mongo Tom Telegram Bot Implementation - Enhanced Version
Handles all Telegram bot interactions, productivity tracking, and advanced features
"""

import logging
import time
from collections import defaultdict
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from roast_generator import RoastGenerator
from models import create_tables, get_or_create_user, get_db, User, RoastHistory, ProductivityEvent
from notion_integration import NotionIntegration
from scheduler import MongoTomScheduler
from media_handler import MediaHandler
from insult_packs import InsultPackManager
from distraction_detector import DistractionDetector
from rate_limiter import GPTRateLimiter
from datetime import datetime, timedelta

class MongoTomBot:
    def __init__(self, telegram_token: str, openai_api_key: str):
        """Initialize enhanced Mongo Tom bot with all features"""
        self.telegram_token = telegram_token
        self.roast_generator = RoastGenerator(openai_api_key)
        self.logger = logging.getLogger(__name__)
        
        # Initialize all subsystems
        self.notion = NotionIntegration()
        self.media_handler = MediaHandler()
        self.insult_packs = InsultPackManager()
        self.distraction_detector = DistractionDetector()
        self.gpt_rate_limiter = GPTRateLimiter(max_requests=5, window_seconds=3600)
        
        # Rate limiting: track user message timestamps
        self.user_last_message = defaultdict(float)
        self.rate_limit_seconds = 5  # Minimum 5 seconds between roasts per user
        
        # Initialize the application
        self.application = Application.builder().token(telegram_token).build()
        
        # Initialize scheduler (will be started after bot starts)
        self.scheduler = None
        
        # Create database tables
        create_tables()
        
        self._setup_handlers()
    
    def _setup_handlers(self):
        """Set up command and message handlers"""
        # Basic command handlers
        self.application.add_handler(CommandHandler("start", self.start_command))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("roast", self.roast_command))
        self.application.add_handler(CommandHandler("status", self.status_command))
        
        # Enhanced command handlers
        self.application.add_handler(CommandHandler("score", self.score_command))
        self.application.add_handler(CommandHandler("report", self.report_command))
        self.application.add_handler(CommandHandler("roastme", self.roastme_command))
        self.application.add_handler(CommandHandler("motivate", self.motivate_command))
        self.application.add_handler(CommandHandler("abuse", self.abuse_command))
        
        # Settings and configuration commands
        self.application.add_handler(CommandHandler("settings", self.settings_command))
        self.application.add_handler(CommandHandler("notion", self.notion_command))
        self.application.add_handler(CommandHandler("pack", self.pack_command))
        self.application.add_handler(CommandHandler("language", self.language_command))
        self.application.add_handler(CommandHandler("usage", self.usage_command))
        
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
            "• /usage - Check your GPT usage limits\n"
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
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /status command - check OpenAI API connectivity"""
        if not update.message:
            return
            
        await update.message.reply_text("🔄 Checking OpenAI connection, hold your horses...")
        
        try:
            # Test OpenAI API connectivity
            test_response = await self.roast_generator.generate_roast(
                "Status check.", 
                "System Test"
            )
            
            if test_response and len(test_response) > 10:
                status_msg = (
                    "✅ **OpenAI Status: OPERATIONAL**\n\n"
                    f"API Response: {test_response[:100]}{'...' if len(test_response) > 100 else ''}\n\n"
                    "All systems ready to absolutely destroy you! 🔥💀"
                )
            else:
                status_msg = (
                    "⚠️ **OpenAI Status: DEGRADED**\n\n"
                    "API is responding but with weak-ass responses. "
                    "Might still roast you, but probably won't hurt as much! 😤"
                )
                
        except Exception as e:
            self.logger.error(f"Status check failed: {e}")
            status_msg = (
                "❌ **OpenAI Status: DOWN**\n\n"
                f"Error: {str(e)[:200]}{'...' if len(str(e)) > 200 else ''}\n\n"
                "Fallback roasts are active - you'll still get destroyed, "
                "just with pre-written insults instead of AI creativity! 💀"
            )
        
        await update.message.reply_text(status_msg, parse_mode='Markdown')
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle all incoming text messages with enhanced analysis and roasts"""
        if not update.effective_user or not update.message or not update.message.text:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        message_text = update.message.text
        
        # Update user in database and get/create user record
        user = get_or_create_user(user_id, username, update.effective_user.first_name)
        
        # Analyze message for distractions and productivity signals
        distraction_analysis = self.distraction_detector.analyze_message(message_text, username, user_id)
        
        # Check rate limiting
        if not self._check_rate_limit(int(user_id)):
            await update.message.reply_text(
                "Hold your fucking horses! I'm still recovering from absolutely destroying you last time. "
                "Give me a moment to reload my arsenal of insults, you impatient asshole. 🔄"
            )
            return
        
        # Check GPT usage rate limiting
        if not self.gpt_rate_limiter.can_use_gpt(user_id):
            usage_stats = self.gpt_rate_limiter.get_user_usage(user_id)
            await update.message.reply_text(
                f"Whoa there, {username}! You've used up your {usage_stats['max_requests']} GPT roasts "
                f"for this hour. Even my AI needs a break from your stupidity! 😤\n\n"
                f"Try again in {usage_stats['time_until_reset_minutes']:.0f} minutes, you greedy dipshit. "
                f"Or get a fucking premium subscription if you want unlimited abuse! 💰"
            )
            return
        
        # Generate appropriate roast based on analysis
        if distraction_analysis['roast_worthy']:
            # Special distraction roast
            roast = self.distraction_detector.generate_distraction_roast(distraction_analysis, username)
            roast_type = 'distraction'
        else:
            # Regular roast
            roast_type = 'message'
        
        await self._send_enhanced_roast(update, message_text, roast_type, distraction_analysis)
    
    async def score_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show user's shame/win scores and statistics"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        # Get user stats
        user = get_or_create_user(user_id, username, update.effective_user.first_name)
        distraction_stats = self.distraction_detector.get_user_distraction_stats(user_id)
        
        score_report = f"""📊 **SHAME SCOREBOARD for {username}**

**Current Scores:**
• Shame Score: {user.shame_score:.1f}/10 🔥
• Win Score: {user.win_score:.1f}/10 ✨
• Productivity Streak: {user.productivity_streak} days
• Total Roasts Received: {user.total_roasts_received}
• Distraction Count: {user.distraction_count}

**This Week's Disasters:**
• Total Distractions: {distraction_stats.get('total_distractions', 0)}
• Time Wasting Incidents: {distraction_stats.get('time_wasting_incidents', 0)}
• Excuse Count: {distraction_stats.get('excuse_count', 0)}
• Productivity Score: {distraction_stats.get('productivity_score', 0):.1f}

**Verdict:** {await self._generate_score_verdict(user, distraction_stats)}

Keep disappointing me, {username}! 💀"""

        await update.message.reply_text(score_report, parse_mode='Markdown')
    
    async def report_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate detailed productivity report"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        # Generate comprehensive report
        if self.scheduler:
            daily_report = await self.scheduler._generate_user_daily_report(user_id)
            await update.message.reply_text(daily_report, parse_mode='Markdown')
        else:
            await update.message.reply_text(
                f"Report system loading, {username}. Try again in a moment, you impatient fuck! 🔄"
            )
    
    async def roastme_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate an extra brutal roast on demand"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        # Check rate limiting
        if not self._check_rate_limit(update.effective_user.id):
            await update.message.reply_text(
                "Patience, dipshit! Even I need time to craft the perfect destruction! ⏰"
            )
            return
        
        # Generate extra brutal roast
        brutal_prompt = f"Generate the most savage, brutal roast possible for {username}. They specifically asked to be destroyed. Show no mercy, use maximum profanity and creativity."
        roast = await self.roast_generator.generate_roast(brutal_prompt, username)
        
        # Create media package for enhanced roast
        media_package = await self.media_handler.create_roast_package(roast, "savage")
        await self.media_handler.send_media_roast(self.application.bot, update.effective_chat.id, media_package)
        
        # Record in database
        self._record_roast_history(user_id, roast, "roastme_command", 5.0)
    
    async def motivate_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate 'motivational' content (still brutal but slightly encouraging)"""
        if not update.effective_user or not update.message:
            return
            
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        motivational_roasts = [
            f"Listen up, {username}! You're a fucking disaster, but you're MY disaster! Now get off your ass and prove you're not completely hopeless! 💪🔥",
            f"Motivational speech for {username}: You suck, you know you suck, everyone knows you suck. Now use that rage to stop sucking! Channel your inner disappointment into productivity! ⚡",
            f"Hey {username}, you want motivation? Here it is: You're currently failing at life, but the beautiful thing about rock bottom is there's nowhere to go but up! Start climbing, dipshit! 🏔️",
            f"Tough love time, {username}: You have the potential to be less of a disappointment than you currently are. That's... something, I guess. Now fucking use it! 🌟",
            f"Pep talk for {username}: You're not the worst person I've ever roasted (that's a low bar), so maybe you can achieve something today. Shock me with your competence! ⚡💀"
        ]
        
        import random
        motivational_roast = random.choice(motivational_roasts)
        await update.message.reply_text(motivational_roast)
    
    async def abuse_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Deliver random abuse for masochistic users"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        # Check rate limiting
        if not self._check_rate_limit(update.effective_user.id):
            await update.message.reply_text(
                "Even my abuse has standards, {username}! Wait your fucking turn! ⏰"
            )
            return
        
        # Get user's custom pack or use default
        user = get_or_create_user(user_id, username, update.effective_user.first_name)
        pack_name = user.custom_insult_pack or "savage"
        
        # Generate random abuse using selected pack
        abuse_prompt = self.insult_packs.generate_custom_roast_prompt(
            pack_name, user.language or "en", username, "requested random abuse"
        )
        
        abuse = await self.roast_generator.generate_roast(abuse_prompt, username)
        
        # Create media package
        media_package = await self.media_handler.create_roast_package(abuse, "brutal")
        await self.media_handler.send_media_roast(self.application.bot, update.effective_chat.id, media_package)
        
        # Record in database
        self._record_roast_history(user_id, abuse, "abuse_command", 4.0)
    
    async def settings_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show and manage user settings"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        user = get_or_create_user(user_id, username, update.effective_user.first_name)
        
        settings_text = f"""⚙️ **SETTINGS for {username}**

**Abuse Preferences:**
• Daily Reports: {'✅' if user.daily_reports_enabled else '❌'} 
• Weekly Reports: {'✅' if user.weekly_reports_enabled else '❌'}
• Random Abuse: {'✅' if user.random_abuse_enabled else '❌'}
• Notion Integration: {'✅' if user.notion_integration_enabled else '❌'}

**Customization:**
• Language: {user.language or 'English'}
• Insult Pack: {user.custom_insult_pack or 'savage (default)'}

**Commands to modify settings:**
• `/pack [name]` - Change insult style
• `/language [code]` - Change language
• `/notion [database_id]` - Setup Notion integration

Want to change something? Use the commands above, or just suffer with the defaults! 🔧"""

        await update.message.reply_text(settings_text, parse_mode='Markdown')
    
    async def notion_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Setup or manage Notion integration"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        # Parse command arguments
        command_args = context.args
        
        if not command_args:
            # Show current status and instructions
            user = get_or_create_user(user_id, username, update.effective_user.first_name)
            
            if user.notion_integration_enabled:
                notion_text = f"""📝 **NOTION INTEGRATION for {username}**

Status: ✅ Connected
Database ID: {user.notion_database_id}

I'm currently tracking your Notion tasks and will roast you for incomplete ones! 

Commands:
• `/notion disable` - Disable integration
• `/notion sync` - Force sync tasks
• `/notion status` - Show task status"""
            else:
                notion_text = f"""📝 **NOTION SETUP for {username}**

Status: ❌ Not connected

To connect your Notion:
1. Go to https://www.notion.so/my-integrations
2. Create a new integration
3. Copy the integration secret
4. Share your database with the integration
5. Get your database ID from the URL
6. Use: `/notion [database_id]`

Then I'll track your tasks and roast you for procrastinating! 📋💀"""
            
            await update.message.reply_text(notion_text, parse_mode='Markdown')
            return
        
        # Handle notion commands
        if command_args[0].lower() == "disable":
            # Disable notion integration
            user = get_or_create_user(user_id, username, update.effective_user.first_name)
            user.notion_integration_enabled = False
            user.notion_database_id = None
            
            db = get_db()
            db.merge(user)
            db.commit()
            db.close()
            
            await update.message.reply_text(
                f"Notion integration disabled, {username}. Now I can't track your failures automatically. How disappointing! 📝❌"
            )
        
        elif command_args[0].lower() == "sync":
            # Force sync tasks
            tasks = await self.notion.sync_user_tasks(user_id)
            await update.message.reply_text(
                f"Synced {len(tasks)} tasks, {username}. Time to see how much you're failing! 🔄📋"
            )
        
        elif command_args[0].lower() == "status":
            # Show task status
            incomplete_tasks = await self.notion.get_incomplete_tasks(user_id)
            overdue_tasks = await self.notion.get_overdue_tasks(user_id)
            
            status_text = f"""📊 **NOTION TASK STATUS for {username}**

• Incomplete Tasks: {len(incomplete_tasks)}
• Overdue Tasks: {len(overdue_tasks)} 🚨

{f"Most shameful overdue task: {overdue_tasks[0].task_title}" if overdue_tasks else "No overdue tasks (surprisingly!)"}

Stop procrastinating and finish your shit! 💀"""
            
            await update.message.reply_text(status_text, parse_mode='Markdown')
        
        else:
            # Setup with database ID
            database_id = command_args[0]
            success = await self.notion.setup_user_notion(user_id, database_id)
            
            if success:
                await update.message.reply_text(
                    f"Notion integration setup successful, {username}! Now I can track your incompetence in real-time! 📝✅"
                )
            else:
                await update.message.reply_text(
                    f"Failed to setup Notion, {username}. Check your database ID and integration settings, dipshit! 📝❌"
                )
    
    async def pack_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Change insult pack/style"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        command_args = context.args
        
        if not command_args:
            # Show available packs
            available_packs = self.insult_packs.get_available_packs()
            pack_descriptions = []
            
            for pack_name in available_packs:
                description = self.insult_packs.get_pack_description(pack_name)
                pack_descriptions.append(description)
            
            pack_text = f"""🎭 **INSULT PACKS for {username}**

Available styles:
{chr(10).join(pack_descriptions)}

Use: `/pack [name]` to switch styles
Example: `/pack gamer` for gaming insults

Choose your preferred method of destruction! 💀"""

    
    async def usage_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show user's GPT usage statistics"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        
        usage_stats = self.gpt_rate_limiter.get_user_usage(user_id)
        
        usage_text = f"""📊 **GPT USAGE STATS for {username}**

**Current Period:**
• Requests Used: {usage_stats['requests_used']}/{usage_stats['max_requests']} 🔥
• Requests Remaining: {usage_stats['requests_remaining']} ✨
• Time Window: {usage_stats['window_hours']} hours
• Reset in: {usage_stats['time_until_reset_minutes']:.0f} minutes ⏰

**Rate Limit Status:** {'🚫 MAXED OUT' if usage_stats['requests_remaining'] == 0 else '✅ AVAILABLE'}

Stop being so fucking needy, {username}! Use your roasts wisely! 💀"""

        await update.message.reply_text(usage_text, parse_mode='Markdown')

            
            await update.message.reply_text(pack_text, parse_mode='Markdown')
        else:
            # Set pack
            pack_name = command_args[0].lower()
            
            if pack_name in self.insult_packs.get_available_packs():
                user = get_or_create_user(user_id, username, update.effective_user.first_name)
                user.custom_insult_pack = pack_name
                
                db = get_db()
                db.merge(user)
                db.commit()
                db.close()
                
                await update.message.reply_text(
                    f"Insult pack changed to '{pack_name}', {username}! Prepare for {pack_name} style destruction! 🎭💀"
                )
            else:
                await update.message.reply_text(
                    f"Pack '{pack_name}' not found, {username}! Use `/pack` to see available options, moron! 🤦"
                )
    
    async def language_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Change language for roasts"""
        if not update.effective_user or not update.message:
            return
            
        user_id = str(update.effective_user.id)
        username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
        command_args = context.args
        
        if not command_args:
            available_languages = self.insult_packs.get_available_languages()
            
            lang_text = f"""🌍 **LANGUAGE SETTINGS for {username}**

Available languages:
• en - English (default)
• es - Spanish 
• fr - French
• de - German

Use: `/language [code]` to switch
Example: `/language es` for Spanish roasts

Choose your preferred language of abuse! 🗣️💀"""
            
            await update.message.reply_text(lang_text, parse_mode='Markdown')
        else:
            lang_code = command_args[0].lower()
            
            if lang_code in self.insult_packs.get_available_languages():
                user = get_or_create_user(user_id, username, update.effective_user.first_name)
                user.language = lang_code
                
                db = get_db()
                db.merge(user)
                db.commit()
                db.close()
                
                await update.message.reply_text(
                    f"Language changed to {lang_code}, {username}! Now you can be disappointed in multiple languages! 🌍💀"
                )
            else:
                await update.message.reply_text(
                    f"Language '{lang_code}' not supported, {username}! Use `/language` to see options! 🤦"
                )
    
    async def _send_enhanced_roast(self, update: Update, user_message: str, roast_type: str, analysis: dict):
        """Send enhanced roast with media and analysis"""
        if not update.message or not update.effective_user:
            return
            
        try:
            user_id = str(update.effective_user.id)
            username = update.effective_user.username or update.effective_user.first_name or "Anonymous"
            
            # Show typing indicator
            await update.message.chat.send_action(action="typing")
            
            # Get user preferences
            user = get_or_create_user(user_id, username, update.effective_user.first_name)
            
            # Generate roast based on type and analysis
            if roast_type == 'distraction' and analysis.get('roast_worthy'):
                roast = self.distraction_detector.generate_distraction_roast(analysis, username)
                context = analysis.get('distraction_type', 'general')
            else:
                # Generate custom roast using user's preferences
                pack_name = user.custom_insult_pack or "savage"
                language = user.language or "en"
                
                if pack_name in self.insult_packs.get_available_packs():
                    prompt = self.insult_packs.generate_custom_roast_prompt(
                        pack_name, language, username, user_message
                    )
                else:
                    prompt = f"Roast {username} about: {user_message}"
                
                roast = await self.roast_generator.generate_roast(prompt, username)
                context = "general"
            
            # Create media package for enhanced experience
            media_package = await self.media_handler.create_roast_package(roast, context)
            
            # Send the complete roast package
            await self.media_handler.send_media_roast(self.application.bot, update.effective_chat.id, media_package)
            
            # Calculate brutality score
            brutality_score = self._calculate_brutality_score(roast, analysis)
            
            # Record in database
            self._record_roast_history(user_id, roast, roast_type, brutality_score)
            
            # Update user stats
            self._update_user_stats(user_id, brutality_score, analysis)
            
        except Exception as e:
            self.logger.error(f"Error in enhanced roast: {e}")
            
            # Fallback to simple roast
            backup_roasts = [
                "Even my advanced roasting system is broken from trying to process your fucking stupidity! 🤖💥",
                "System overload! Your pathetic existence crashed my creativity algorithms!",
                "Error 404: Cannot compute a roast brutal enough for your level of failure!",
                "My AI just filed a complaint with HR about having to deal with your dumbass."
            ]
            
            import random
            backup_roast = random.choice(backup_roasts)
            await update.message.reply_text(backup_roast)
    
    def _calculate_brutality_score(self, roast: str, analysis: dict) -> float:
        """Calculate a brutality score for the roast"""
        score = 3.0  # Base score
        
        # Add points for profanity
        profanity_words = ['fuck', 'shit', 'damn', 'hell', 'ass', 'bitch']
        profanity_count = sum(1 for word in profanity_words if word in roast.lower())
        score += profanity_count * 0.3
        
        # Add points for length and creativity
        if len(roast) > 200:
            score += 0.5
        if len(roast) > 400:
            score += 0.5
        
        # Add points for distraction-specific roasts
        if analysis.get('is_distraction'):
            score += 1.0
        if analysis.get('time_wasting_detected'):
            score += 1.5
        if analysis.get('excuse_detected'):
            score += 1.0
        
        return min(score, 10.0)  # Cap at 10
    
    def _record_roast_history(self, user_id: str, roast: str, roast_type: str, score: float):
        """Record roast in database"""
        try:
            db = get_db()
            
            roast_record = RoastHistory(
                user_telegram_id=user_id,
                roast_text=roast,
                roast_type=roast_type,
                score=score
            )
            
            db.add(roast_record)
            db.commit()
            db.close()
            
        except Exception as e:
            self.logger.error(f"Error recording roast history: {e}")
    
    def _update_user_stats(self, user_id: str, brutality_score: float, analysis: dict):
        """Update user statistics"""
        try:
            db = get_db()
            user = db.query(User).filter_by(telegram_id=user_id).first()
            
            if user:
                user.total_roasts_received += 1
                user.shame_score += brutality_score * 0.1
                user.last_active = datetime.utcnow()
                
                # Update productivity metrics
                if analysis.get('productivity_signals'):
                    user.win_score += len(analysis['productivity_signals']) * 0.1
                    user.productivity_streak += 1
                else:
                    user.productivity_streak = 0  # Reset streak if no productivity
                
                db.commit()
                db.refresh(user)
            
            db.close()
            
        except Exception as e:
            self.logger.error(f"Error updating user stats: {e}")
            self.logger.error(f"Error details: {type(e).__name__}: {str(e)}")
    
    async def _generate_score_verdict(self, user, distraction_stats: dict) -> str:
        """Generate a verdict based on user scores"""
        shame_score = user.shame_score
        win_score = user.win_score
        
        if shame_score > 8.0:
            return "Absolutely fucking pathetic! You're a walking disaster!"
        elif shame_score > 6.0:
            return "Pretty disappointing, but what else is new?"
        elif shame_score > 4.0:
            return "Mediocre failure, nothing special."
        elif win_score > shame_score:
            return "Surprisingly not completely terrible. Don't get cocky!"
        else:
            return "Balanced disappointment - equally pathetic and boring."
    
    async def start_bot(self):
        """Start the bot and all background services"""
        try:
            # Initialize scheduler
            self.scheduler = MongoTomScheduler(self, self.roast_generator)
            
            # Start scheduler in background
            await self.scheduler.start_scheduler()
            
            self.logger.info("Mongo Tom bot started successfully with all enhanced features!")
            
            # Run polling (this will keep the bot running)
            await self.application.run_polling(close_loop=False)
            
        except Exception as e:
            self.logger.error(f"Error starting bot: {e}")
            raise
        finally:
            # Cleanup
            if self.scheduler:
                await self.scheduler.stop_scheduler()
    
    async def stop_bot(self):
        """Stop the bot and cleanup"""
        if self.scheduler:
            await self.scheduler.stop_scheduler()
    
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
