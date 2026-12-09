from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, CheckConstraint

from app.database import Base


# User is a Python class, but SQLAlchemy maps it to the users table.
class User(Base):
    # This is the table name that will be created in SQLite.
    __tablename__ = "users"

    # user_id is the primary key. SQLite will generate it automatically.
    user_id = Column(Integer, primary_key=True, index=True)

    # nullable=False means this column is required.
    name = Column(String, nullable=False)

    # email must be unique, to prevent duplicate users.
    email = Column(String, unique=True, nullable=False)

    # Store the hashed password rather than the original password.
    password_hash = Column(String, nullable=False)

# Topic is a Python class, but SQLAlchemy maps it to the topics table.
class Topic(Base):
    # This is the table name that will be created in SQLite.
    __tablename__ = "topics"

    # topic_id is the primary key. SQLite will generate it automatically.
    topic_id = Column(Integer, primary_key=True, index=True)

    # nullable=False means this column is required.
    name = Column(String, unique=True, nullable=False)

    # Restrict topic names to the four permitted topics.
    __table_args__ = (
        CheckConstraint("name IN ('Politics', 'Health', 'Sport', 'Tech')"),
    )    

# Post is a Python class, but SQLAlchemy maps it to the posts table.
class Post(Base):
    # This is the table name that will be created in SQLite.
    __tablename__ = "posts"

    # post_id is the primary key. SQLite will generate it automatically.
    post_id = Column(Integer, primary_key=True, index=True)

    # user_id serves as a Foreign Key in this table.
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False) 

    # title will be in string format and cannot be null.
    title = Column(String, nullable=False)

    # message body will represent the actual message that users are trying to post.
    body = Column(Text, nullable=False)

    # created_at is in DateTime format and represents when the time and date the post was published.
    created_at = Column(DateTime, nullable=False)

    # expires_at is in DateTime format and represents the time and date that the post expires.
    expires_at = Column(DateTime, nullable=False)

    __table_args__ = (
        CheckConstraint("expires_at > created_at"),
    )

# PostTopic is a Python class, but SQLAlchemy maps it to the post_topics table.
class PostTopic(Base):
    # This is the table name that will be created in SQLite.
    __tablename__ = "post_topics"

    # post_id is a foreign key and part of the composite primary key. 
    post_id = Column(Integer, ForeignKey("posts.post_id"), primary_key=True, nullable=False)

    # topic_id is a foreign key and part of the composite primary key.
    topic_id = Column(Integer, ForeignKey("topics.topic_id"), primary_key=True, nullable=False)


# Reaction is a Python class, but SQLAlchemy maps it to the reactions table.
class Reaction(Base):
    # This is the table name that will be created in SQLite.
    __tablename__ = "reactions"

    # user_id is as a Foreign Key and part of the composite primary key.
    user_id = Column(Integer, ForeignKey("users.user_id"), primary_key=True, nullable=False) 

    # post_id is a foreign key and part of the composite primary key. 
    post_id = Column(Integer, ForeignKey("posts.post_id"), primary_key=True, nullable=False)

    # reaction_type represents whether a user likes or dislikes a post.
    reaction_type = Column(String, nullable=False)

    # Restrict reaction_type to the permitted values.
    __table_args__ = (
        CheckConstraint("reaction_type IN ('like', 'dislike')"),
    )

# Comment is a Python class, but SQLAlchemy maps it to the comments table.
class Comment(Base):
    # This is the table name that will be created in SQLite.
    __tablename__ = "comments"

    # comment_id is the primary key. SQLite will generate it automatically.
    comment_id = Column(Integer, primary_key=True, index=True)

    # user_id is as a Foreign Key referencing the users table.
    user_id = Column(Integer, ForeignKey("users.user_id"), nullable=False) 

    # post_id is a foreign key referencing the posts table. 
    post_id = Column(Integer, ForeignKey("posts.post_id"), nullable=False)

    # message body will represent the actual comment that users are trying to make on a post.
    body = Column(Text, nullable=False)

    # created_at is in DateTime format and represents the time and date the comment was published.
    created_at = Column(DateTime, nullable=False)
