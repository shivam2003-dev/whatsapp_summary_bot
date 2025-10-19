"""
Database models and operations for message storage.
"""
from datetime import datetime, timedelta
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from config import Config

Base = declarative_base()


class Message(Base):
    """WhatsApp message model."""
    
    __tablename__ = 'messages'
    
    id = Column(Integer, primary_key=True)
    message_sid = Column(String(255), unique=True, nullable=False)
    from_number = Column(String(50), nullable=False)
    to_number = Column(String(50), nullable=False)
    body = Column(Text, nullable=False)
    timestamp = Column(DateTime, nullable=False, default=datetime.utcnow)
    
    def __repr__(self):
        return f"<Message(from={self.from_number}, timestamp={self.timestamp})>"


class Database:
    """Database manager for message storage."""
    
    def __init__(self, database_url: str = None):
        """Initialize database connection."""
        self.database_url = database_url or Config.DATABASE_URL
        self.engine = create_engine(self.database_url)
        self.SessionLocal = sessionmaker(bind=self.engine)
        
        # Create tables
        Base.metadata.create_all(self.engine)
    
    def get_session(self) -> Session:
        """Get a new database session."""
        return self.SessionLocal()
    
    def save_message(
        self,
        message_sid: str,
        from_number: str,
        to_number: str,
        body: str,
        timestamp: datetime = None
    ) -> Message:
        """Save a new message to the database."""
        session = self.get_session()
        try:
            # Check if message already exists
            existing = session.query(Message).filter_by(message_sid=message_sid).first()
            if existing:
                return existing
            
            message = Message(
                message_sid=message_sid,
                from_number=from_number,
                to_number=to_number,
                body=body,
                timestamp=timestamp or datetime.utcnow()
            )
            session.add(message)
            session.commit()
            session.refresh(message)
            return message
        finally:
            session.close()
    
    def get_messages_since(
        self,
        hours: int,
        from_number: Optional[str] = None
    ) -> List[Message]:
        """Get messages from the last X hours."""
        session = self.get_session()
        try:
            since_time = datetime.utcnow() - timedelta(hours=hours)
            query = session.query(Message).filter(Message.timestamp >= since_time)
            
            if from_number:
                query = query.filter(Message.from_number == from_number)
            
            messages = query.order_by(Message.timestamp.asc()).all()
            return messages
        finally:
            session.close()
    
    def get_all_messages(
        self,
        from_number: Optional[str] = None,
        limit: int = 100
    ) -> List[Message]:
        """Get recent messages with optional filtering."""
        session = self.get_session()
        try:
            query = session.query(Message)
            
            if from_number:
                query = query.filter(Message.from_number == from_number)
            
            messages = query.order_by(Message.timestamp.desc()).limit(limit).all()
            return list(reversed(messages))
        finally:
            session.close()
    
    def clear_old_messages(self, days: int = 30):
        """Delete messages older than specified days."""
        session = self.get_session()
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            deleted = session.query(Message).filter(Message.timestamp < cutoff_date).delete()
            session.commit()
            return deleted
        finally:
            session.close()
