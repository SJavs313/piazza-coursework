from fastapi import Depends, APIRouter, HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from datetime import datetime, timezone
from app import clock

from app import models
from app import schemas
from app.database import get_db
from app.security import get_current_user

router = APIRouter()

# Determine whether a post is live or expired.
def get_post_status(expires_at: datetime) -> schemas.PostStatus:
    if clock.utc_now() >= expires_at.replace(tzinfo=timezone.utc):
        return "Expired"

    return "Live"

# Endpoint for creating a new post.
@router.post("", response_model=schemas.PostResponse, status_code=201)
def create_post(
    post: schemas.PostCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Generate the creation timestamp in UTC.
    created_at = clock.utc_now()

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
        status=get_post_status(db_post.expires_at),
        likes=0,
        dislikes=0,
        comments=[]
    )

# Endpoint for retrieving a post by its ID.
@router.get("/{post_id}", response_model=schemas.PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):    

    # Retrieves the requested post.
    db_post = (
        db.query(models.Post)
        .filter(models.Post.post_id == post_id)
        .first()
    )

    # Returns 404 if the post does not exist.
    if db_post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )
    
    return build_post_response(db_post, db)

# Constructs the response for a retrieved post.
def build_post_response(
    db_post: models.Post,
    db: Session
) -> schemas.PostResponse:
    post_id = db_post.post_id

    # Retrieves the topics associated with the post.
    topics = (
        db.query(models.Topic)
        .join(models.PostTopic)
        .filter(models.PostTopic.post_id == post_id)
        .all()
    )

    # Counts the likes associated with the post.
    likes = (
        db.query(models.Reaction)
        .filter(
            models.Reaction.post_id == post_id,
            models.Reaction.reaction_type == "like"
        )
        .count()
    )

    # Counts the dislikes associated with the post.
    dislikes = (
        db.query(models.Reaction)
        .filter(
            models.Reaction.post_id == post_id,
            models.Reaction.reaction_type == "dislike"
        )
        .count()
    )

    # Retrieves the comments associated with the post.
    comments = (
        db.query(models.Comment)
        .filter(models.Comment.post_id == post_id)
        .all()
    )

    # Returns the requested post.
    return schemas.PostResponse(
        post_id=db_post.post_id,
        user_id=db_post.user_id,
        title=db_post.title,
        body=db_post.body,
        topics=[topic.name for topic in topics],
        created_at=db_post.created_at.replace(tzinfo=timezone.utc),
        expires_at=db_post.expires_at.replace(tzinfo=timezone.utc),
        status=get_post_status(db_post.expires_at),
        likes=likes,
        dislikes=dislikes,
        comments=[
            schemas.CommentResponse(
                comment_id=comment.comment_id,
                user_id=comment.user_id,
                post_id=comment.post_id,
                body=comment.body,
                created_at=comment.created_at.replace(tzinfo=timezone.utc)
            )
            for comment in comments
        ]
    )

# Endpoint for retrieving posts with optional topic and status filters.
@router.get("", response_model=list[schemas.PostResponse])
def get_posts(
    topic: schemas.TopicName | None = None,
    status: schemas.PostStatus | None = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.Post)

    # Filter posts by topic if provided.
    if topic is not None:
        query = (
            query.join(models.PostTopic)
            .join(models.Topic)
            .filter(models.Topic.name == topic)
        )

    # Retrieve the current UTC timestamp.
    now = clock.utc_now().replace(tzinfo=None)

    # Filter posts by status if provided.
    if status == "Live":
        query = query.filter(models.Post.expires_at > now)

    elif status == "Expired":
        query = query.filter(models.Post.expires_at <= now)

    # Retrieve matching posts.
    posts = query.all()

    # Construct the response for each post.
    return [
        build_post_response(post, db)
        for post in posts
    ]

# Determines the required reaction transition for direct unit testing.
def reaction_transition(existing_value, requested_value):
    if existing_value is None:
        return "create"

    if existing_value == requested_value:
        return "unchanged"

    return "switch"


# Endpoint for adding or updating a reaction to a post.
@router.put("/{post_id}/reaction", response_model=schemas.ReactionResponse)
def react_to_post(
    post_id: int,
    reaction: schemas.ReactionCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Retrieves the requested post.
    db_post = (
        db.query(models.Post)
        .filter(models.Post.post_id == post_id)
        .first()
    )

    # Rejects reactions to nonexistent posts.
    if db_post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    # Rejects reactions to expired posts.
    if get_post_status(db_post.expires_at) == "Expired":
        raise HTTPException(
            status_code=409,
            detail="Post has expired"
        )

    # Prevents users from reacting to their own posts.
    if db_post.user_id == current_user.user_id:
        raise HTTPException(
            status_code=403,
            detail="Cannot react to your own post"
        )

    # Checks whether the user has already reacted.
    existing_reaction = (
        db.query(models.Reaction)
        .filter(
            models.Reaction.post_id == post_id,
            models.Reaction.user_id == current_user.user_id
        )
        .first()
    )

    # Determines the user's existing reaction value.
    existing_value = None

    if existing_reaction is not None:
        existing_value = existing_reaction.reaction_type

    # Determines the required reaction transition.
    transition = reaction_transition(existing_value, reaction.value)

    # Creates a reaction if one does not already exist.
    if transition == "create":
        db_reaction = models.Reaction(
            post_id=post_id,
            user_id=current_user.user_id,
            reaction_type=reaction.value
        )
        db.add(db_reaction)

    # Updates the existing reaction if it has changed.
    elif transition == "switch":
        existing_reaction.reaction_type = reaction.value
        
    db.commit()

    # Retrieves the updated reaction counts.
    post_response = build_post_response(db_post, db)

    return schemas.ReactionResponse(
        post_id=post_id,
        likes=post_response.likes,
        dislikes=post_response.dislikes
    )


# Endpoint for creating a comment on a post.
@router.post("/{post_id}/comments", response_model=schemas.CommentResponse, status_code=201)
def create_comment(
    post_id: int,
    comment: schemas.CommentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Retrieves the requested post.
    db_post = (
        db.query(models.Post)
        .filter(models.Post.post_id == post_id)
        .first()
    )

    # Rejects comments on nonexistent posts.
    if db_post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    # Rejects comments on expired posts.
    if get_post_status(db_post.expires_at) == "Expired":
        raise HTTPException(
            status_code=409,
            detail="Post has expired"
        )

    # Creates a new comment record.
    db_comment = models.Comment(
        post_id=post_id,
        user_id=current_user.user_id,
        body=comment.body,
        created_at=clock.utc_now().replace(tzinfo=None)
    )

    # Stores the comment in the database.
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)

    # Returns the newly created comment.
    return schemas.CommentResponse(
        comment_id=db_comment.comment_id,
        user_id=db_comment.user_id,
        post_id=db_comment.post_id,
        body=db_comment.body,
        created_at=db_comment.created_at.replace(tzinfo=timezone.utc)
    )    
