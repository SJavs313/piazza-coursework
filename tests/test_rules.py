from datetime import datetime, timedelta, timezone

import pytest

from app import clock
from app.routers.posts import get_post_status, reaction_transition
from app import schemas
from app.routers.topics import post_ranking


# Tests post status before, at and after the expiry timestamp.
@pytest.mark.parametrize(
    "seconds, expected",
    [(-1, "Live"), (0, "Expired"), (1, "Expired")]
)
def test_post_expiry_boundary(seconds, expected, monkeypatch):
    expires_at = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)
    now = expires_at + timedelta(seconds=seconds)

    monkeypatch.setattr(clock, "utc_now", lambda: now)

    assert get_post_status(expires_at) == expected

# Tests the creation, repetition and switching of reactions.
@pytest.mark.parametrize(
    "existing_value, requested_value, expected",
    [
        (None, "like", "create"),
        (None, "dislike", "create"),
        ("like", "like", "unchanged"),
        ("dislike", "dislike", "unchanged"),
        ("like", "dislike", "switch"),
        ("dislike", "like", "switch")
    ]
)
def test_reaction_transition(existing_value, requested_value, expected):
    assert reaction_transition(existing_value, requested_value) == expected

# Creates a sample post for ranking unit tests.
def make_post(post_id, likes, dislikes, created_at):
    return schemas.PostResponse(
        post_id=post_id,
        user_id=1,
        title="Test post",
        body="Test message",
        topics=["Tech"],
        created_at=created_at,
        expires_at=created_at + timedelta(days=1),
        status="Live",
        likes=likes,
        dislikes=dislikes,
        comments=[]
    )

# Tests ranking based on the combined number of likes and dislikes.
def test_ranking_by_reaction_count():
    created_at = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)

    post1 = make_post(1, 2, 1, created_at)
    post2 = make_post(2, 3, 2, created_at)

    assert max([post1, post2], key=post_ranking) == post2    

# Tests ranking when posts have equal reaction counts.
def test_ranking_by_creation_timestamp():
    created_at = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)

    post1 = make_post(1, 2, 1, created_at)
    post2 = make_post(2, 1, 2, created_at + timedelta(seconds=1))

    assert max([post1, post2], key=post_ranking) == post2

# Tests ranking when reaction counts and creation timestamps are equal.
def test_ranking_by_post_id():
    created_at = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)

    post1 = make_post(1, 2, 1, created_at)
    post2 = make_post(2, 2, 1, created_at)

    assert max([post2, post1], key=post_ranking) == post1

# Tests ranking of posts without reactions.
def test_ranking_zero_reactions():
    created_at = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)

    post1 = make_post(1, 0, 0, created_at)
    post2 = make_post(2, 0, 0, created_at + timedelta(seconds=1))

    assert max([post1, post2], key=post_ranking) == post2