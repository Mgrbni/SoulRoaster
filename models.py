"""
Database models for Mongo Tom bot
Tracks user statistics, scores, and interaction history
"""

import os
from datetime import datetime, timedelta
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Float, Boolean, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.dialects.postgresql import UUID
import uuid

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    telegram_id = Column(String, unique=True, nullable=False)
    username = Column(String)
    first_name = Column(String)
    language = Column(String, default='en')
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow)
    
    # Productivity tracking
    total_roasts_received = Column(Integer, default=0)
    shame_score = Column(Float, default=0.0)
    win_score = Column(Float, default=0.0)
    productivity_streak = Column(Integer, default=0)
    distraction_count = Column(Integer, default=0)
    
    # Settings
    daily_reports_enabled = Column(Boolean, default=True)
    weekly_reports_enabled = Column(Boolean, default=True)
    random_abuse_enabled = Column(Boolean, default=True)
    notion_integration_enabled = Column(Boolean, default=False)
    notion_database_id = Column(String, nullable=True)
    
    # Custom insult packs
    custom_insult_pack = Column(String, nullable=True)


class RoastHistory(Base):
    __tablename__ = 'roast_history'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_telegram_id = Column(String, nullable=False)
    roast_text = Column(Text, nullable=False)
    trigger_message = Column(Text)
    roast_type = Column(String)  # 'message', 'command', 'scheduled', 'productivity'
    timestamp = Column(DateTime, default=datetime.utcnow)
    score = Column(Float, default=0.0)  # Brutality score


class ProductivityEvent(Base):
    __tablename__ = 'productivity_events'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_telegram_id = Column(String, nullable=False)
    event_type = Column(String, nullable=False)  # 'task_complete', 'task_failed', 'distraction', 'goal_set'
    description = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    points = Column(Float, default=0.0)
    meta_data = Column(JSON)  # Additional data like task details, etc.



class ScheduledAbuse(Base):
    __tablename__ = 'scheduled_abuse'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_telegram_id = Column(String, nullable=False)
    scheduled_time = Column(DateTime, nullable=False)
    abuse_type = Column(String, nullable=False)  # 'productivity_reminder', 'random_abuse', 'goal_check'
    message = Column(Text)
    executed = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class NotionTask(Base):
    __tablename__ = 'notion_tasks'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_telegram_id = Column(String, nullable=False)
    notion_page_id = Column(String, nullable=False)
    task_title = Column(String, nullable=False)
    status = Column(String, default='Not started')  # 'Not started', 'In progress', 'Done'
    due_date = Column(DateTime, nullable=True)
    priority = Column(String, default='Medium')
    last_updated = Column(DateTime, default=datetime.utcnow)
    roast_count = Column(Integer, default=0)  # How many times roasted for this task


# Database connection and session management
DATABASE_URL = os.getenv('DATABASE_URL')
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def create_tables():
    """Create all database tables"""
    Base.metadata.create_all(bind=engine)

def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        return db
    finally:
        pass  # Don't close here, let caller handle it

def get_or_create_user(telegram_id: str, username: str = None, first_name: str = None):
    """Get existing user or create new one"""
    db = get_db()
    try:
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            user = User(
                telegram_id=telegram_id,
                username=username,
                first_name=first_name
            )
            db.add(user)
            db.commit()
            db.refresh(user)
        else:
            # Update user info if provided
            if username:
                user.username = username
            if first_name:
                user.first_name = first_name
            user.last_active = datetime.utcnow()
            db.commit()
            db.refresh(user)  # Ensure user is bound to session
        
        # Detach user from session to avoid session issues
        db.expunge(user)
        return user
    finally:
        db.close()