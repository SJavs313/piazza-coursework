from fastapi import Depends, APIRouter, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from datetime import datetime, timezone

from app import models
from app import schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter()

# Endpoint for creating a new post.
@router.post("", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Generate the creation timestamp in UTC.
    created_at = datetime.now(timezone.utc)

    # Convert the expiry timestamp provided by the user to UTC.
    expires_at = post.expires_at.astimezone(timezone.utc)

    # Ensure that the expiry timestamp is later than the creation timestamp.
    if expires_at <= created_at:
        raise HTTPException(
            status_code=422,
            detail="Expiry timestamp must be later than creation timestamp"
        )

    # Remove duplicate topic names from the request.
    topic_names = list(dict.fromkeys(post.topics))    

    # Retrieve the selected topics from the database.
    topics = (
        db.query(models.Topic)
        .filter(models.Topic.name.in_(topic_names))
        .all()
    )

    # Creates a new post record.
    db_post = models.Post(
        user_id=current_user.user_id,
        title=post.title,
        body=post.body,
        created_at=created_at.replace(tzinfo=None),
        expires_at=expires_at.replace(tzinfo=None)
    )
    
        
    try:
        # Add the post to the database session.
        db.add(db_post)
        db.flush()

        # Associate the post with each selected topic.
        for topic in topics:
            post_topic = models.PostTopic(
                post_id=db_post.post_id,
                topic_id=topic.topic_id
            )
            db.add(post_topic)

        # Commit the database transaction.
        db.commit()

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create post"
        )

    db.refresh(db_post)

    # Return the newly created post.
    return schemas.PostResponse(
        post_id=db_post.post_id,
        user_id=db_post.user_id,
        title=db_post.title,
        body=db_post.body,
        topics=[topic.name for topic in topics],
        created_at=db_post.created_at.replace(tzinfo=timezone.utc),
        expires_at=db_post.expires_at.replace(tzinfo=timezone.utc),
        status="Live",
        likes=0,
        dislikes=0,
        comments=[]
    )