from sqlalchemy import Column, Integer, String, ForeignKey, Table
from database import Base
from sqlalchemy.orm import relationship


post_tags = Table(
    'post_tags', Base.metadata,
    Column('post_id', Integer, ForeignKey('posts.id')),
    Column('tag_id', Integer, ForeignKey('tags.id'))
)

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String)
    password = Column(String)

    profile = relationship('Profile', back_populates='user', uselist=False, foreign_keys='Profile.user_id')
    posts = relationship("Post", back_populates="author") 


class Profile(Base):
    __tablename__ = 'profiles'
    id = Column(Integer, primary_key=True, index=True)
    bio = Column(String)
    user_id = Column(Integer, ForeignKey('users.id'))
    user = relationship('User', back_populates='profile', foreign_keys=[user_id])
    favorite_games = Column(String, default='Any games')
    best_friend_id = Column(Integer, ForeignKey('users.id'), nullable=True)
    best_friend = relationship('User', foreign_keys=[best_friend_id])
    avatar_url = Column(String, default='static/default_avatar.png')


class Post(Base):
    __tablename__ = 'posts'

    id = Column(Integer, primary_key=True)
    title = Column(String)
    text = Column(String)
    image_url = Column(String, nullable=True)

    author_id = Column(Integer, ForeignKey('users.id'))
    author = relationship('User', back_populates='posts')

    
    comments = relationship('Comment', back_populates='post_rel')
    
 
    tags = relationship("Tag", secondary=post_tags, back_populates="posts")


class Comment(Base):
    __tablename__ = 'comments'

    id = Column(Integer, primary_key=True)
    commentary = Column(String)

    commentator_id = Column(Integer, ForeignKey('users.id'))
    commentator = relationship('User')

    post_id = Column(Integer, ForeignKey('posts.id'))
    post_rel = relationship('Post', back_populates='comments')

class Tag(Base):
    __tablename__ = 'tags'

    id = Column(Integer, primary_key=True)
    tag = Column(String, unique=True) 

    posts = relationship("Post", secondary=post_tags, back_populates="tags")