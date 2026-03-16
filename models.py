from sqlalchemy import Column, Integer, String, JSON, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class Question(Base):

    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)

    topic = Column(String)
    question = Column(Text)
    type = Column(String)

    options = Column(JSON, nullable=True)

    answer = Column(String)
    difficulty = Column(String)

    source_pdf = Column(String)