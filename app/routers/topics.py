from fastapi import Depends, APIRouter
from sqlalchemy.orm import Session

from app import clock
from app import models
from app import schemas
from app.database import get_db
from app.security import get_current_user
from app.routers.posts import build_post_response

router = APIRouter()


# Determines the ranking of a post.
def post_ranking(post: schemas.PostResponse):
    return (
        post.likes + post.dislikes,
        post.created_at,
        -post.post_id
    )


# Endpoint for retrieving the most-active live post for a topic.
@router.get("/{topic}/most-active", response_model=list[schemas.PostResponse])
def get_most_active_post(
    topic: schemas.TopicName,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Retrieves the current UTC timestamp.
    now = clock.utc_now().replace(tzinfo=None)

    # Retrieves live posts belonging to the requested topic.
    posts = (
        db.query(models.Post)
        .join(models.PostTopic)
        .join(models.Topic)
        .filter(
            models.Topic.name == topic,
            models.Post.expires_at > now
        )
        .all()
    )

    # Returns an empty list if no live posts exist.
    if not posts:
        return []

    # Constructs the response for each post.
    post_responses = [
        build_post_response(post, db)
        for post in posts
    ]

    # Selects the highest-ranked post.
    most_active = max(post_responses, key=post_ranking)

    return [most_active]