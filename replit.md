# Mongo Tom Telegram Bot

## Overview

Mongo Tom is a Telegram bot that generates creative roasts using OpenAI's GPT-4o model. The bot responds to user messages with witty, sarcastic commentary while maintaining a consistent personality. It features rate limiting to prevent spam and includes fallback mechanisms for error handling.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Bot Architecture
The application follows a modular design with clear separation of concerns:

- **MongoTomBot (bot.py)**: Main bot controller that handles Telegram interactions, command routing, and rate limiting
- **RoastGenerator (roast_generator.py)**: Dedicated service for OpenAI API integration and roast generation
- **main.py**: Application entry point with environment configuration and logging setup

### Design Patterns
- **Single Responsibility**: Each class has a focused purpose (bot handling vs roast generation)
- **Dependency Injection**: API keys are injected into classes rather than hardcoded
- **Async/Await**: Non-blocking operations for both Telegram and OpenAI API calls
- **Error Handling**: Graceful degradation with fallback roasts when API calls fail

### Rate Limiting
Implements user-based rate limiting with a 5-second cooldown period between roasts per user to prevent spam and manage API costs.

### Personality System
The bot maintains an extremely brutal and savage character with zero filter. Uses explicit language, creative profanity, and maximum cruelty in all roasts. Completely unfiltered with harsh insults and offensive language designed to be as brutal as possible.

### Threading Model
Uses thread pool execution for synchronous OpenAI API calls within the async Telegram bot framework, preventing blocking operations.

## External Dependencies

### APIs and Services
- **Telegram Bot API**: Primary interface for receiving messages and sending responses
- **OpenAI API**: GPT-4o model for generating creative roasts and maintaining conversational context

### Python Libraries
- **python-telegram-bot**: Telegram bot framework for handling updates and commands
- **openai**: Official OpenAI Python client for API interactions
- **python-dotenv**: Environment variable management for secure token storage

### Environment Variables
- `TELEGRAM_BOT_TOKEN`: Authentication token for Telegram Bot API
- `OPENAI_API_KEY`: API key for OpenAI services

### Infrastructure Requirements
- Python 3.7+ runtime environment
- Network access for external API calls
- Environment variable storage for sensitive credentials