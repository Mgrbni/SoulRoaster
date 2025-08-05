"""
Notion integration for tracking tasks and productivity
Connects to user's Notion databases to monitor task completion
"""

import os
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from notion_client import Client
from models import get_db, NotionTask, ProductivityEvent, get_or_create_user

logger = logging.getLogger(__name__)

class NotionIntegration:
    def __init__(self):
        self.notion_token = os.getenv('NOTION_INTEGRATION_SECRET')
        self.client = Client(auth=self.notion_token) if self.notion_token else None
        
    async def setup_user_notion(self, telegram_id: str, database_id: str) -> bool:
        """Set up Notion integration for a user"""
        if not self.client:
            return False
            
        try:
            # Test connection to the database
            response = self.client.databases.query(database_id=database_id, page_size=1)
            
            # Update user's Notion settings
            db = get_db()
            try:
                user = get_or_create_user(telegram_id)
                user.notion_integration_enabled = True
                user.notion_database_id = database_id
                db.commit()
                return True
            finally:
                db.close()
                
        except Exception as e:
            logger.error(f"Failed to setup Notion for user {telegram_id}: {e}")
            return False
    
    async def sync_user_tasks(self, telegram_id: str) -> List[Dict]:
        """Sync tasks from user's Notion database"""
        if not self.client:
            return []
            
        db = get_db()
        try:
            user = db.query(get_or_create_user.__class__).filter_by(telegram_id=telegram_id).first()
            if not user or not user.notion_integration_enabled or not user.notion_database_id:
                return []
            
            # Query Notion database
            response = self.client.databases.query(
                database_id=user.notion_database_id,
                sorts=[{"timestamp": "last_edited_time", "direction": "descending"}]
            )
            
            synced_tasks = []
            for page in response.get('results', []):
                task_data = self._parse_notion_page(page)
                if task_data:
                    # Update or create task in our database
                    existing_task = db.query(NotionTask).filter_by(
                        user_telegram_id=telegram_id,
                        notion_page_id=page['id']
                    ).first()
                    
                    if existing_task:
                        existing_task.task_title = task_data['title']
                        existing_task.status = task_data['status']
                        existing_task.due_date = task_data.get('due_date')
                        existing_task.priority = task_data.get('priority', 'Medium')
                        existing_task.last_updated = datetime.utcnow()
                    else:
                        new_task = NotionTask(
                            user_telegram_id=telegram_id,
                            notion_page_id=page['id'],
                            task_title=task_data['title'],
                            status=task_data['status'],
                            due_date=task_data.get('due_date'),
                            priority=task_data.get('priority', 'Medium')
                        )
                        db.add(new_task)
                    
                    synced_tasks.append(task_data)
            
            db.commit()
            return synced_tasks
            
        except Exception as e:
            logger.error(f"Failed to sync tasks for user {telegram_id}: {e}")
            return []
        finally:
            db.close()
    
    def _parse_notion_page(self, page: Dict) -> Optional[Dict]:
        """Parse Notion page data into our task format"""
        try:
            properties = page.get('properties', {})
            
            # Extract title (usually from 'Name' or 'Title' property)
            title = "Untitled Task"
            for prop_name, prop_data in properties.items():
                if prop_data.get('type') == 'title' and prop_data.get('title'):
                    title = ''.join([t.get('plain_text', '') for t in prop_data['title']])
                    break
            
            # Extract status
            status = "Not started"
            for prop_name, prop_data in properties.items():
                if 'status' in prop_name.lower() and prop_data.get('type') == 'select':
                    if prop_data.get('select'):
                        status = prop_data['select'].get('name', 'Not started')
                    break
                elif 'status' in prop_name.lower() and prop_data.get('type') == 'multi_select':
                    if prop_data.get('multi_select'):
                        status = ', '.join([s.get('name', '') for s in prop_data['multi_select']])
                    break
            
            # Extract due date
            due_date = None
            for prop_name, prop_data in properties.items():
                if 'due' in prop_name.lower() and prop_data.get('type') == 'date':
                    if prop_data.get('date') and prop_data['date'].get('start'):
                        try:
                            due_date = datetime.fromisoformat(prop_data['date']['start'].replace('Z', '+00:00'))
                        except:
                            pass
                    break
            
            # Extract priority
            priority = "Medium"
            for prop_name, prop_data in properties.items():
                if 'priority' in prop_name.lower() and prop_data.get('type') == 'select':
                    if prop_data.get('select'):
                        priority = prop_data['select'].get('name', 'Medium')
                    break
            
            return {
                'title': title,
                'status': status,
                'due_date': due_date,
                'priority': priority,
                'page_id': page['id']
            }
            
        except Exception as e:
            logger.error(f"Failed to parse Notion page: {e}")
            return None
    
    async def get_overdue_tasks(self, telegram_id: str) -> List[NotionTask]:
        """Get user's overdue tasks for roasting purposes"""
        db = get_db()
        try:
            now = datetime.utcnow()
            overdue_tasks = db.query(NotionTask).filter(
                NotionTask.user_telegram_id == telegram_id,
                NotionTask.due_date < now,
                NotionTask.status.notin_(['Done', 'Completed', 'Finished'])
            ).all()
            
            return overdue_tasks
        finally:
            db.close()
    
    async def get_incomplete_tasks(self, telegram_id: str) -> List[NotionTask]:
        """Get user's incomplete tasks"""
        db = get_db()
        try:
            incomplete_tasks = db.query(NotionTask).filter(
                NotionTask.user_telegram_id == telegram_id,
                NotionTask.status.notin_(['Done', 'Completed', 'Finished'])
            ).all()
            
            return incomplete_tasks
        finally:
            db.close()
    
    async def record_task_roast(self, task_id: int):
        """Record that we roasted user about a specific task"""
        db = get_db()
        try:
            task = db.query(NotionTask).filter_by(id=task_id).first()
            if task:
                task.roast_count += 1
                db.commit()
        finally:
            db.close()