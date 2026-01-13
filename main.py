from fastapi import FastAPI, HTTPException, Depends, File, UploadFile, Form
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
import shutil
import os
import uuid

# Project imports
import models
from database import engine, get_db
from hash import Hash
from auth2 import create_token, get_current_user
from schemas import CommentCreate

# Initialize database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Gamegram API")

# Media setup
POSTS_IMAGE_DIR = "static/posts"
os.makedirs(POSTS_IMAGE_DIR, exist_ok=True)
app.mount('/static', StaticFiles(directory='static'), name='static')

ALLOWED_TYPES = ['image/jpeg', 'image/png', 'image/webp']

# --- AUTHENTICATION ---

@app.post('/register', tags=["Auth"])
def register(username: str, password: str, db: Session = Depends(get_db)):
    """Register a new user and create an empty profile."""
    if db.query(models.User).filter(models.User.username == username).first():
        raise HTTPException(status_code=400, detail='Username already exists')
    
    new_user = models.User(username=username, password=Hash.bcrypt(password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    db.add(models.Profile(user_id=new_user.id))
    db.commit()
    return {'status': 'success', 'user_id': new_user.id}

@app.post("/token", tags=["Auth"])
def login(username: str, password: str, db: Session = Depends(get_db)):
    """Login to receive a JWT access token."""
    user = db.query(models.User).filter(models.User.username == username).first()
    if not user or not Hash.verify(user.password, password):
        raise HTTPException(status_code=401, detail='Invalid username or password')
    
    token = create_token(data={'sub': user.username})
    return {'access_token': token, 'token_type': 'bearer'}

# --- CONTENT ---

@app.post('/create_post', tags=["Content"])
async def create_post(
    title: str = Form(...), 
    text: str = Form(...),
    tags: str = Form(None), 
    file: UploadFile = File(None), 
    current_user: models.User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    """Create a post with an image and tags."""
    image_url = None
    if file:
        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(status_code=400, detail='Invalid file type')
        
        filename = f"{uuid.uuid4()}.{file.filename.split('.')[-1]}"
        path = f"{POSTS_IMAGE_DIR}/{filename}"
        with open(path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        image_url = path

    new_post = models.Post(title=title, text=text, author_id=current_user.id, image_url=image_url)

    if tags:
        for name in [t.strip() for t in tags.split(',')]:
            tag_obj = db.query(models.Tag).filter(models.Tag.tag == name).first()
            if not tag_obj:
                tag_obj = models.Tag(tag=name)
            new_post.tags.append(tag_obj)

    db.add(new_post)
    db.commit()
    return {"status": "success", "post_id": new_post.id}

@app.get("/posts", tags=["Content"])
def get_feed(db: Session = Depends(get_db)):
    """Get all posts with author, tags, and comments info."""
    posts = db.query(models.Post).all()
    results = []
    for post in posts:
        results.append({
            "id": post.id,
            "title": post.title,
            "author": post.author.username,
            "tags": [t.tag for t in post.tags],
            "comments": [{"user": c.commentator.username, "text": c.commentary} for c in post.comments]
        })
    return results