"""
Scheduler for random abuse, productivity reminders, and reports
Handles all scheduled messaging and background tasks
"""

import asyncio
import random
import logging
from datetime import datetime, timedelta
from typing import List
from models import get_db, User, ScheduledAbuse, ProductivityEvent, RoastHistory
from roast_generator import RoastGenerator
from notion_integration import NotionIntegration
import pytz

logger = logging.getLogger(__name__)

class MongoTomScheduler:
    def __init__(self, bot_instance, roast_generator: RoastGenerator):
        self.bot = bot_instance
        self.roast_generator = roast_generator
        self.notion = NotionIntegration()
        self.running = False
        
        # Scheduled abuse templates
        self.random_abuse_templates = [
            "Hey {username}, just checking in to remind you that you're still a disappointment! 💀",
            "Time for your hourly reality check, {username}: you're still fucking up! 🔥",
            "Random abuse delivery! {username}, what pathetic thing are you doing right now? 🤡",
            "Productivity check, {username}! Still procrastinating like the loser you are? ⏰",
            "Breaking news: {username} is still as useless as yesterday! More at never! 📰",
            "Hey {username}, I was just thinking about how much of a disaster you are. Carry on! 💥"
        ]
        
        self.productivity_reminders = [
            "Get back to fucking work, {username}! Those tasks won't complete themselves! 💪",
            "Reminder: {username}, stop being a lazy piece of shit and be productive! 🔥",
            "Productivity alert! {username}, what have you accomplished today besides disappointing everyone? 📋",
            "Time to stop sucking, {username}! Go finish something for once in your miserable life! ⚡",
            "Work reminder for {username}: Stop scrolling and start achieving, you absolute waste of space! 📱"
        ]
    
    async def start_scheduler(self):
        """Start the background scheduler"""
        self.running = True
        logger.info("Starting Mongo Tom scheduler...")
        
        # Start background tasks
        asyncio.create_task(self._schedule_random_abuse())
        asyncio.create_task(self._schedule_productivity_reminders())
        asyncio.create_task(self._process_scheduled_messages())
        asyncio.create_task(self._generate_daily_reports())
        asyncio.create_task(self._generate_weekly_reports())
        asyncio.create_task(self._sync_notion_tasks())
        asyncio.create_task(self._detect_inactivity())
    
    async def stop_scheduler(self):
        """Stop the scheduler"""
        self.running = False
        logger.info("Stopping Mongo Tom scheduler...")
    
    async def _schedule_random_abuse(self):
        """Schedule random abuse messages for users"""
        while self.running:
            try:
                db = get_db()
                users = db.query(User).filter(User.random_abuse_enabled == True).all()
                db.close()
                
                for user in users:
                    # Random interval between 30 minutes to 4 hours
                    delay = random.randint(1800, 14400)
                    scheduled_time = datetime.utcnow() + timedelta(seconds=delay)
                    
                    message = random.choice(self.random_abuse_templates).format(
                        username=user.username or user.first_name or "Anonymous"
                    )
                    
                    self._create_scheduled_message(
                        user.telegram_id,
                        scheduled_time,
                        'random_abuse',
                        message
                    )
                
                # Check every hour for new scheduling
                await asyncio.sleep(3600)
                
            except Exception as e:
                logger.error(f"Error in random abuse scheduler: {e}")
                await asyncio.sleep(300)  # Wait 5 minutes on error
    
    async def _schedule_productivity_reminders(self):
        """Schedule productivity reminder messages"""
        while self.running:
            try:
                db = get_db()
                users = db.query(User).filter(User.random_abuse_enabled == True).all()
                db.close()
                
                for user in users:
                    # Schedule productivity reminders every 2-6 hours during work hours
                    now = datetime.utcnow()
                    
                    # Schedule next reminder for work hours (9 AM - 6 PM UTC)
                    next_hour = random.randint(9, 18)
                    next_reminder = now.replace(hour=next_hour, minute=random.randint(0, 59), second=0, microsecond=0)
                    
                    if next_reminder <= now:
                        next_reminder += timedelta(days=1)
                    
                    message = random.choice(self.productivity_reminders).format(
                        username=user.username or user.first_name or "Anonymous"
                    )
                    
                    self._create_scheduled_message(
                        user.telegram_id,
                        next_reminder,
                        'productivity_reminder',
                        message
                    )
                
                # Check every 2 hours
                await asyncio.sleep(7200)
                
            except Exception as e:
                logger.error(f"Error in productivity reminder scheduler: {e}")
                await asyncio.sleep(300)
    
    async def _process_scheduled_messages(self):
        """Process and send scheduled messages"""
        while self.running:
            try:
                db = get_db()
                now = datetime.utcnow()
                
                # Get messages due for sending
                due_messages = db.query(ScheduledAbuse).filter(
                    ScheduledAbuse.scheduled_time <= now,
                    ScheduledAbuse.executed == False
                ).all()
                
                for message in due_messages:
                    try:
                        # Send the message
                        await self.bot.application.bot.send_message(
                            chat_id=message.user_telegram_id,
                            text=message.message
                        )
                        
                        # Mark as executed
                        message.executed = True
                        
                        # Record in roast history
                        roast_record = RoastHistory(
                            user_telegram_id=message.user_telegram_id,
                            roast_text=message.message,
                            roast_type=message.abuse_type,
                            score=3.0  # Scheduled abuse gets medium score
                        )
                        db.add(roast_record)
                        
                    except Exception as e:
                        logger.error(f"Failed to send scheduled message to {message.user_telegram_id}: {e}")
                        message.executed = True  # Mark as executed to avoid retry loops
                
                db.commit()
                db.close()
                
                # Check every minute
                await asyncio.sleep(60)
                
            except Exception as e:
                logger.error(f"Error processing scheduled messages: {e}")
                await asyncio.sleep(60)
    
    async def _generate_daily_reports(self):
        """Generate daily productivity and shame reports"""
        while self.running:
            try:
                now = datetime.utcnow()
                
                # Check if it's 8 PM UTC (adjust for different timezones later)
                if now.hour == 20 and now.minute < 5:  # 5-minute window
                    db = get_db()
                    users = db.query(User).filter(User.daily_reports_enabled == True).all()
                    
                    for user in users:
                        report = await self._generate_user_daily_report(user.telegram_id)
                        
                        try:
                            await self.bot.application.bot.send_message(
                                chat_id=user.telegram_id,
                                text=report,
                                parse_mode='Markdown'
                            )
                        except Exception as e:
                            logger.error(f"Failed to send daily report to {user.telegram_id}: {e}")
                    
                    db.close()
                
                # Check every 5 minutes
                await asyncio.sleep(300)
                
            except Exception as e:
                logger.error(f"Error generating daily reports: {e}")
                await asyncio.sleep(300)
    
    async def _generate_weekly_reports(self):
        """Generate weekly shame and productivity summaries"""
        while self.running:
            try:
                now = datetime.utcnow()
                
                # Check if it's Sunday 7 PM UTC
                if now.weekday() == 6 and now.hour == 19 and now.minute < 5:
                    db = get_db()
                    users = db.query(User).filter(User.weekly_reports_enabled == True).all()
                    
                    for user in users:
                        report = await self._generate_user_weekly_report(user.telegram_id)
                        
                        try:
                            await self.bot.application.bot.send_message(
                                chat_id=user.telegram_id,
                                text=report,
                                parse_mode='Markdown'
                            )
                        except Exception as e:
                            logger.error(f"Failed to send weekly report to {user.telegram_id}: {e}")
                    
                    db.close()
                
                # Check every 5 minutes
                await asyncio.sleep(300)
                
            except Exception as e:
                logger.error(f"Error generating weekly reports: {e}")
                await asyncio.sleep(300)
    
    async def _sync_notion_tasks(self):
        """Periodically sync Notion tasks and roast for overdue ones"""
        while self.running:
            try:
                db = get_db()
                users = db.query(User).filter(User.notion_integration_enabled == True).all()
                
                for user in users:
                    # Sync tasks
                    await self.notion.sync_user_tasks(user.telegram_id)
                    
                    # Check for overdue tasks to roast about
                    overdue_tasks = await self.notion.get_overdue_tasks(user.telegram_id)
                    
                    for task in overdue_tasks:
                        if task.roast_count < 3:  # Don't spam too much
                            roast_prompt = f"Roast {user.username or user.first_name} for not completing their overdue task: {task.task_title}"
                            roast = await self.roast_generator.generate_roast(roast_prompt, user.username or user.first_name or "Anonymous")
                            
                            try:
                                await self.bot.application.bot.send_message(
                                    chat_id=user.telegram_id,
                                    text=f"🚨 OVERDUE TASK ALERT 🚨\n\n{roast}"
                                )
                                
                                await self.notion.record_task_roast(task.id)
                                
                            except Exception as e:
                                logger.error(f"Failed to send overdue task roast to {user.telegram_id}: {e}")
                
                db.close()
                
                # Sync every 2 hours
                await asyncio.sleep(7200)
                
            except Exception as e:
                logger.error(f"Error syncing Notion tasks: {e}")
                await asyncio.sleep(1800)  # Wait 30 minutes on error
    
    async def _detect_inactivity(self):
        """Detect user inactivity and send abuse"""
        while self.running:
            try:
                db = get_db()
                cutoff_time = datetime.utcnow() - timedelta(hours=4)
                
                inactive_users = db.query(User).filter(
                    User.last_active < cutoff_time,
                    User.random_abuse_enabled == True
                ).all()
                
                for user in inactive_users:
                    inactivity_roasts = [
                        f"Where the fuck are you, {user.username or user.first_name}? Gone missing again like the disappointment you are? 👻",
                        f"Hey {user.username or user.first_name}, it's been hours since you last disappointed me. Are you dead or just being extra useless? 💀",
                        f"Missing in action: {user.username or user.first_name}. Last seen being a complete failure. If found, please return to productivity! 🔍"
                    ]
                    
                    roast = random.choice(inactivity_roasts)
                    
                    try:
                        await self.bot.application.bot.send_message(
                            chat_id=user.telegram_id,
                            text=roast
                        )
                        
                        # Update last_active to avoid spam
                        user.last_active = datetime.utcnow()
                        
                    except Exception as e:
                        logger.error(f"Failed to send inactivity roast to {user.telegram_id}: {e}")
                
                db.commit()
                db.close()
                
                # Check every hour
                await asyncio.sleep(3600)
                
            except Exception as e:
                logger.error(f"Error detecting inactivity: {e}")
                await asyncio.sleep(1800)
    
    def _create_scheduled_message(self, user_telegram_id: str, scheduled_time: datetime, abuse_type: str, message: str):
        """Create a scheduled message in the database"""
        db = get_db()
        try:
            scheduled_abuse = ScheduledAbuse(
                user_telegram_id=user_telegram_id,
                scheduled_time=scheduled_time,
                abuse_type=abuse_type,
                message=message
            )
            db.add(scheduled_abuse)
            db.commit()
        finally:
            db.close()
    
    async def _generate_user_daily_report(self, telegram_id: str) -> str:
        """Generate a brutal daily report for a user"""
        db = get_db()
        try:
            user = db.query(User).filter_by(telegram_id=telegram_id).first()
            today = datetime.utcnow().date()
            
            # Get today's roasts and events
            todays_roasts = db.query(RoastHistory).filter(
                RoastHistory.user_telegram_id == telegram_id,
                RoastHistory.timestamp >= datetime.combine(today, datetime.min.time())
            ).count()
            
            todays_events = db.query(ProductivityEvent).filter(
                ProductivityEvent.user_telegram_id == telegram_id,
                ProductivityEvent.timestamp >= datetime.combine(today, datetime.min.time())
            ).all()
            
            # Calculate daily stats
            completed_tasks = len([e for e in todays_events if e.event_type == 'task_complete'])
            failed_tasks = len([e for e in todays_events if e.event_type == 'task_failed'])
            distractions = len([e for e in todays_events if e.event_type == 'distraction'])
            
            report = f"""📊 **DAILY SHAME REPORT for {user.username or user.first_name}**
            
Today's Pathetic Statistics:
• Roasts Received: {todays_roasts} (well deserved!)
• Tasks Completed: {completed_tasks} (surprisingly not zero)
• Tasks Failed: {failed_tasks} (as expected from you)
• Distractions: {distractions} (focus, dipshit!)
• Shame Score: {user.shame_score:.1f}/10
• Win Score: {user.win_score:.1f}/10

**Mongo Tom's Assessment:**
{await self._generate_daily_assessment(user, completed_tasks, failed_tasks, distractions)}

Stop being such a disappointment tomorrow! 💀"""
            
            return report
            
        finally:
            db.close()
    
    async def _generate_user_weekly_report(self, telegram_id: str) -> str:
        """Generate a brutal weekly summary"""
        db = get_db()
        try:
            user = db.query(User).filter_by(telegram_id=telegram_id).first()
            week_ago = datetime.utcnow() - timedelta(days=7)
            
            # Get week's data
            weeks_roasts = db.query(RoastHistory).filter(
                RoastHistory.user_telegram_id == telegram_id,
                RoastHistory.timestamp >= week_ago
            ).count()
            
            weeks_events = db.query(ProductivityEvent).filter(
                ProductivityEvent.user_telegram_id == telegram_id,
                ProductivityEvent.timestamp >= week_ago
            ).all()
            
            # Calculate weekly stats
            completed_tasks = len([e for e in weeks_events if e.event_type == 'task_complete'])
            failed_tasks = len([e for e in weeks_events if e.event_type == 'task_failed'])
            total_distractions = len([e for e in weeks_events if e.event_type == 'distraction'])
            
            report = f"""📈 **WEEKLY HUMILIATION SUMMARY for {user.username or user.first_name}**

This Week's Disasters:
• Total Roasts: {weeks_roasts}
• Tasks Completed: {completed_tasks}
• Tasks Failed: {failed_tasks}
• Total Distractions: {total_distractions}
• Productivity Streak: {user.productivity_streak} days
• Overall Shame Score: {user.shame_score:.1f}/10

**Weekly Performance Grade: F- (Fucking Terrible)**

{await self._generate_weekly_assessment(user, completed_tasks, failed_tasks, total_distractions)}

Try to suck less next week! 🔥"""
            
            return report
            
        finally:
            db.close()
    
    async def _generate_daily_assessment(self, user, completed: int, failed: int, distractions: int) -> str:
        """Generate a personalized daily assessment roast"""
        if completed == 0 and failed > 0:
            return f"Absolutely fucking pathetic, {user.username or user.first_name}! Zero completed tasks and {failed} failures? You're a walking disaster!"
        elif completed > failed:
            return f"Well shit, {user.username or user.first_name} actually accomplished something today! Don't let it go to your head, it's probably a fluke."
        elif distractions > 5:
            return f"ADHD much, {user.username or user.first_name}? {distractions} distractions today! No wonder you can't get anything done!"
        else:
            return f"Another mediocre day from {user.username or user.first_name}. Not terrible, not great, just disappointingly average as usual."
    
    async def _generate_weekly_assessment(self, user, completed: int, failed: int, distractions: int) -> str:
        """Generate a weekly performance roast"""
        if completed < 5:
            return f"Holy shit, {user.username or user.first_name}, you barely did anything this week! Are you even alive or just decomposing slowly?"
        elif failed > completed:
            return f"More failures than successes this week, {user.username or user.first_name}. That's impressively consistent incompetence!"
        elif distractions > 20:
            return f"You got distracted {distractions} times this week, {user.username or user.first_name}! That's like having the attention span of a fucking goldfish!"
        else:
            return f"Not completely terrible this week, {user.username or user.first_name}. Still disappointed, but marginally less than usual."