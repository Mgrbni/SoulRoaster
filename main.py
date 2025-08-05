#!/usr/bin/env python3
"""
Mongo Tom Bot - Enhanced Main Entry Point
Comprehensive telegram bot with productivity tracking, Notion integration, and brutal roasting
"""

import os
import logging
import asyncio
from dotenv import load_dotenv
from bot import MongoTomBot

# Load environment variables
load_dotenv()

def setup_logging():
    """Configure logging for the bot"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('mongo_tom.log'),
            logging.StreamHandler()
        ]
    )

async def main():
    """Main function to start the enhanced bot"""
    setup_logging()
    logger = logging.getLogger(__name__)
    
    # Get API tokens from environment
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN') or os.getenv('TELEGRAM_TOKEN')
    openai_api_key = os.getenv('OPENAI_API_KEY')

    if not telegram_token:
        logger.error("TELEGRAM_BOT_TOKEN or TELEGRAM_TOKEN environment variable is required")
        return
    
    if not openai_api_key:
        logger.error("OPENAI_API_KEY environment variable is required")
        return
    
    # Optional API keys for enhanced features
    notion_secret = os.getenv('NOTION_INTEGRATION_SECRET')
    giphy_key = os.getenv('GIPHY_API_KEY')
    
    if not notion_secret:
        logger.warning("NOTION_INTEGRATION_SECRET not found - Notion integration will be disabled")
    
    if not giphy_key:
        logger.warning("GIPHY_API_KEY not found - Will use static GIFs")
    
    # Create and start the enhanced bot
    logger.info("🔥 Starting Mongo Tom - Enhanced Brutal Productivity Tracker & Roast Master...")
    logger.info("Features: Notion integration, Scheduled abuse, Media roasts, Distraction detection")
    
    mongo_tom = MongoTomBot(telegram_token, openai_api_key)
    
    try:
        await mongo_tom.start_bot()
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
        await mongo_tom.stop_bot()
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
        await mongo_tom.stop_bot()
        raise

if __name__ == "__main__":
    import asyncio
    try:
        asyncio.get_event_loop().run_until_complete(main())
    except RuntimeError:
        # Already running? Classic Replit shit.
        import nest_asyncio
        nest_asyncio.apply()
        asyncio.get_event_loop().run_until_complete(main())

