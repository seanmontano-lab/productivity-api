from sqlalchemy import Column, Integer, String, Boolean, Float, DateTime, ForeignKey, Date
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class User(Base):
    __tablename__ = "pl_users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    role = Column(String(50), nullable=False)
    firebase_uid = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Category(Base):
    __tablename__ = "pl_categories"

    id = Column(Integer, primary_key=True, index=True)
    category_title = Column(String(255), nullable=False)
    
    projects = relationship("Project", back_populates="category")


class Project(Base):
    __tablename__ = "pl_projects"

    id = Column(Integer, primary_key=True, index=True)
    project_title = Column(String(255), nullable=False)
    category_id = Column(Integer, ForeignKey("pl_categories.id"), nullable=False)
    
    category = relationship("Category", back_populates="projects")
    tasks = relationship("Task", secondary="pl_project_tasks", back_populates="projects")


class Task(Base):
    __tablename__ = "pl_tasks"

    id = Column(Integer, primary_key=True, index=True)
    task_title = Column(String(255), nullable=False)
    
    projects = relationship("Project", secondary="pl_project_tasks", back_populates="tasks")


class ProjectTask(Base):
    __tablename__ = "pl_project_tasks"

    project_id = Column(Integer, ForeignKey("pl_projects.id"), primary_key=True)
    task_id = Column(Integer, ForeignKey("pl_tasks.id"), primary_key=True)


class ProjectOM(Base):
    __tablename__ = "pl_project_om"

    id = Column(Integer, primary_key=True, index=True)
    project_om_title = Column(String(255), nullable=False)


class ProjectDevi(Base):
    __tablename__ = "pl_project_devi"

    id = Column(Integer, primary_key=True, index=True)
    project_devi_title = Column(String(255), nullable=False)


class ProductivityLog(Base):
    __tablename__ = "pl_productivity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("pl_users.id"), nullable=False, index=True)
    category_id = Column(Integer, ForeignKey("pl_categories.id"), nullable=False)
    project_id = Column(Integer, ForeignKey("pl_projects.id"), nullable=False)
    task_id = Column(Integer, ForeignKey("pl_tasks.id"), nullable=False)
    is_planned = Column(Boolean, default=True, nullable=False)
    date = Column(Date, nullable=False, index=True)
    planned_hours = Column(Float, nullable=False)
    actual_hours = Column(Float, nullable=True)
    week_number = Column(Integer, nullable=False, index=True)
    project_om_id = Column(Integer, ForeignKey("pl_project_om.id"), nullable=True)
    project_devi_id = Column(Integer, ForeignKey("pl_project_devi.id"), nullable=True)
    remarks = Column(String(1000), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    user = relationship("User")
    category = relationship("Category")
    project = relationship("Project")
    task = relationship("Task")
    project_om = relationship("ProjectOM")
    project_devi = relationship("ProjectDevi")
