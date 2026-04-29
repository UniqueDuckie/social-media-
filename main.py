from .database import engine, Base
from . import models
from sqlalchemy.orm import Session
from .database import SessionLocal
from . import models

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()




        @app.post("/users/")
def create_user(username: str, db: Session = Depends(get_db)):
    user = models.User(username=username)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


import shutil

@app.post("/posts/")
def create_post(
    username: str = Form(...),
    title: str = Form(...),
    content: str = Form(...),
    image: UploadFile = File(None),
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(models.User.username == username).first()

    image_path = None
    if image:
        image_path = f"images/{image.filename}"
        with open(image_path, "wb") as buffer:
            shutil.copyfileobj(image.file, buffer)

    post = models.Post(
        title=title,
        content=content,
        image=image_path,
        owner=user
    )

    db.add(post)
    db.commit()
    db.refresh(post)
    return post


@app.get("/posts/")
def get_posts(db: Session = Depends(get_db)):
    return db.query(models.Post).all()


@app.get("/users/{username}/posts")
def get_user_posts(username: str, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.username == username).first()
    return user.posts


@app.post("/posts/{post_id}/like")
def like_post(post_id: int, db: Session = Depends(get_db)):
    like = models.Like(post_id=post_id)
    db.add(like)
    db.commit()
    return {"message": "Post liked"}