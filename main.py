#!/usr/bin/env python3
"""
Mongo Tom - A Telegram bot that roasts users with OpenAI GPT-4o
Entry point for the application
"""

import os
import logging
from dotenv import load_dotenv
from bot import MongoTomBot

# Load environment variables
load_dotenv()

def main():
    """Main entry point for Mongo Tom bot"""
    # Configure logging
    logging.basicConfig(
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        level=logging.INFO
    )
    logger = logging.getLogger(__name__)
    
    # Check for required environment variables
    telegram_token = os.getenv('TELEGRAM_BOT_TOKEN') or os.getenv('TELEGRAM_TOKEN')
    openai_api_key = os.getenv('OPENAI_API_KEY')
    
    if not telegram_token:
        logger.error("TELEGRAM_BOT_TOKEN or TELEGRAM_TOKEN environment variable is required")
        return
    
    if not openai_api_key:
        logger.error("OPENAI_API_KEY environment variable is required")
        return
    
    logger.info("Starting Mongo Tom bot...")
    
    # Initialize and start the bot
    bot = MongoTomBot(telegram_token, openai_api_key)
    bot.run()

if __name__ == '__main__':
    main()
