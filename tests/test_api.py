from datetime import datetime, timezone
from app import clock


def test_health_check(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


# Helper to register and authenticate users through Piazza API.
def register_and_login(client, name, email):
    password = "TestPassword123"

    registered = client.post(
        "/auth/register",
        json={
            "name": name,
            "email": email,
            "password": password
        }
     )

    assert registered.status_code == 201

    login = client.post(
        "/auth/login",
        json={
            "email": email,
            "password": password
        }
     )

    assert login.status_code == 200
    return login.json()["access_token"]
    
# TC01 & TC02 All four users register successfully and log in and receive tokens.
def test_registration_and_login(client):

    olga_token = register_and_login(client, "Olga", "olga@example.com")
    assert olga_token

    nick_token = register_and_login(client, "Nick", "nick@example.com")
    assert nick_token

    mary_token = register_and_login(client, "Mary", "mary@example.com")
    assert mary_token

    nestor_token = register_and_login(client, "Nestor", "nestor@example.com")
    assert nestor_token

# Helper to attempt request without token.
def test_missing_token(client):
    olga_token = register_and_login(client, "Olga", "olga@example.com")
    assert olga_token

    #TC03 Olga’s request without a token is rejected
    response = client.get("/posts")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


# Helper to create posts through Piazza API.
def create_post(client, token, title, body, topics, expires_at):
    response = client.post(
        "/posts",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "title": title,
            "body": body,
            "topics": topics,
            "expires_at": expires_at
        }
    )

    assert response.status_code == 201
    return response.json()


# Controlled clock for tests.
def test_using_controlled_clock(client, monkeypatch):
    now = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)
    monkeypatch.setattr(clock, "utc_now", lambda: now)


    # Registers and authenticates Olga.
    olga_token = register_and_login(client, "Olga", "olga@example.com")

    #TC04 Olga creates a Tech post with an expiry timestamp.
    olga_post = create_post(
        client,
        olga_token,
        "Cloud Computing",
        "Introduction to cloud computing",
        ["Tech"],
        "2027-06-01T12:00:00Z"
    )

    assert olga_post["title"] == "Cloud Computing"
    assert olga_post["topics"] == ["Tech"]
    assert olga_post["status"] == "Live"
    assert olga_post["likes"] == 0
    assert olga_post["dislikes"] == 0
    assert olga_post["comments"] == []



    # Registers and authenticate Nick.
    nick_token = register_and_login(client, "Nick", "nick@example.com")

    # TC05 Nick creates another Tech post
    nick_post = create_post(
        client,
        nick_token,
        "Databases & Knowledge management",
        "Introduction to database systems",
        ["Tech"],
        "2027-06-01T12:00:00Z"
    )

    assert nick_post["title"] == "Databases & Knowledge management"
    assert nick_post["topics"] == ["Tech"]
    assert nick_post["status"] == "Live"
    assert nick_post["likes"] == 0
    assert nick_post["dislikes"] == 0
    assert nick_post["comments"] == [] 


    # Registers and authenticate Mary.
    mary_token = register_and_login(client, "Mary", "mary@example.com")

    # TC06 Mary creates another Tech post
    mary_post = create_post(
        client,
        mary_token,
        "Fundamentals of computing",
        "binary numbers",
        ["Tech"],
        "2027-06-01T12:00:00Z"
    )

    assert mary_post["title"] == "Fundamentals of computing"
    assert mary_post["topics"] == ["Tech"]
    assert mary_post["status"] == "Live"
    assert mary_post["likes"] == 0
    assert mary_post["dislikes"] == 0
    assert mary_post["comments"] == []    



    # TC07 Tech browsing returns three posts with no initial reactions or comments.
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {olga_token}"},
        params={"topic": "Tech"}
    )

    assert response.status_code == 200

    posts = response.json()
    assert len(posts) == 3

    for post in posts:
        assert post["topics"] == ["Tech"]
        assert post["likes"] == 0
        assert post["dislikes"] == 0
        assert post["comments"] == []



    # TC08 Nick likes Mary's post.
    response = client.put(
        f"/posts/{mary_post['post_id']}/reaction",
        headers={"Authorization": f"Bearer {nick_token}"},
        json={"value": "like"}
    )

    assert response.status_code == 200
    assert response.json()["likes"] == 1
    assert response.json()["dislikes"] == 0


    # TC08 Olga likes Mary's post.
    response = client.put(
        f"/posts/{mary_post['post_id']}/reaction",
        headers={"Authorization": f"Bearer {olga_token}"},
        json={"value": "like"}
    )

    assert response.status_code == 200
    assert response.json()["likes"] == 2
    assert response.json()["dislikes"] == 0



    # Registers and authenticates Nestor.
    nestor_token = register_and_login(client, "Nestor", "nestor@example.com")

    # TC09 Nester likes Nick's post.
    response = client.put(
        f"/posts/{nick_post['post_id']}/reaction",
        headers={"Authorization": f"Bearer {nestor_token}"},
        json={"value": "like"}
    )

    assert response.status_code == 200
    assert response.json()["likes"] == 1
    assert response.json()["dislikes"] == 0



    # TC09 Nestor dislikes Mary's post.
    response = client.put(
        f"/posts/{mary_post['post_id']}/reaction",
        headers={"Authorization": f"Bearer {nestor_token}"},
        json={"value": "dislike"}
    )

    assert response.status_code == 200
    assert response.json()["likes"] == 2
    assert response.json()["dislikes"] == 1



    # TC10 Count show Mary with two likes and one dislike.
    response = client.get(
        f"/posts/{mary_post['post_id']}",
        headers={"Authorization": f"Bearer {olga_token}"}
    )

    assert response.status_code == 200
    assert response.json()["likes"] == 2
    assert response.json()["dislikes"] == 1


    # TC10 Count show Nick's post with one like.
    response = client.get(
        f"/posts/{nick_post['post_id']}",
        headers={"Authorization": f"Bearer {olga_token}"}
    )

    assert response.status_code == 200
    assert response.json()["likes"] == 1
    assert response.json()["dislikes"] == 0



    # TC11 Mary’s attempt to like her own post is rejected
    response = client.put(
        f"/posts/{mary_post['post_id']}/reaction",
        headers={"Authorization": f"Bearer {mary_token}"},
        json={"value": "like"}
    )

    assert response.status_code == 403
    assert response.json() == {"detail": "Cannot react to your own post"}



    # TC12 Nick's first comment. 
    response = client.post(
        f"/posts/{mary_post['post_id']}/comments",
        headers={"Authorization": f"Bearer {nick_token}"},
        json={"body": "Wow, what a great intro!"}
    )

    assert response.status_code == 201
    assert response.json()["body"] == "Wow, what a great intro!"
    assert response.json()["post_id"] == mary_post["post_id"]
    assert response.json()["user_id"] == nick_post["user_id"]

    # TC12 Nick's second comment.
    response = client.post(
        f"/posts/{mary_post['post_id']}/comments",
        headers={"Authorization": f"Bearer {nick_token}"},
        json={"body": "I'm looking forward to your next post!"}
    )

    assert response.status_code == 201
    assert response.json()["body"] == "I'm looking forward to your next post!"
    assert response.json()["post_id"] == mary_post["post_id"]
    assert response.json()["user_id"] == nick_post["user_id"]


    # TC12 Olga's first comment. 
    response = client.post(
        f"/posts/{mary_post['post_id']}/comments",
        headers={"Authorization": f"Bearer {olga_token}"},
        json={"body": "Amazing!"}
    )

    assert response.status_code == 201
    assert response.json()["body"] == "Amazing!"
    assert response.json()["post_id"] == mary_post["post_id"]
    assert response.json()["user_id"] == olga_post["user_id"]

    # TC12 Olga's second comment.
    response = client.post(
        f"/posts/{mary_post['post_id']}/comments",
        headers={"Authorization": f"Bearer {olga_token}"},
        json={"body": "You sure know your stuff!"}
    )

    assert response.status_code == 201
    assert response.json()["body"] == "You sure know your stuff!"
    assert response.json()["post_id"] == mary_post["post_id"]
    assert response.json()["user_id"] == olga_post["user_id"]

    # TC13 Verify reaction counts and comments when browsing.
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {nestor_token}"},
        params={"topic": "Tech"}
    )

    assert response.status_code == 200

    posts = response.json()
    assert len(posts) == 3

    for post in posts:
        if post["post_id"] == mary_post["post_id"]:
            assert post["likes"] == 2
            assert post["dislikes"] == 1
            assert len(post["comments"]) == 4

            assert {comment["body"] for comment in post["comments"]} == {
                "Wow, what a great intro!",
                "I'm looking forward to your next post!",
                "Amazing!",
                "You sure know your stuff!"
            }

        elif post["post_id"] == nick_post["post_id"]:
            assert post["likes"] == 1
            assert post["dislikes"] == 0
            assert post["comments"] == []

        elif post["post_id"] == olga_post["post_id"]:
            assert post["likes"] == 0
            assert post["dislikes"] == 0
            assert post["comments"] == []

    assert {post["post_id"] for post in posts} == {
        mary_post["post_id"],
        nick_post["post_id"],
        olga_post["post_id"]
    }

    # TC14 Nestor creates a Health post.
    nestor_post = create_post(
        client,
        nestor_token,
        "Healthy Living",
        "An apple a day keeps the Doctor away",
        ["Health"],
        "2027-01-02T12:00:00Z"
    )

    assert nestor_post["title"] == "Healthy Living"
    assert nestor_post["topics"] == ["Health"]
    assert nestor_post["status"] == "Live"
    assert nestor_post["likes"] == 0
    assert nestor_post["dislikes"] == 0
    assert nestor_post["comments"] == []


    # TC15 Verify Health browsing returns Nestor's post.
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {mary_token}"},
        params={"topic": "Health"}
    )

    assert response.status_code == 200

    posts = response.json()
    assert len(posts) == 1
    assert posts[0]["post_id"] == nestor_post["post_id"]
    assert posts[0]["topics"] == ["Health"]
    assert posts[0]["status"] == "Live"

    # TC16 Mary comments on Nestor’s live Health post. 
    response = client.post(
        f"/posts/{nestor_post['post_id']}/comments",
        headers={"Authorization": f"Bearer {mary_token}"},
        json={"body": "Great advice!"}
    )

    assert response.status_code == 201
    assert response.json()["body"] == "Great advice!"
    assert response.json()["post_id"] == nestor_post["post_id"]
    assert response.json()["user_id"] == mary_post["user_id"]

    #TC17

    # Advances the controlled clock to the Health post's expiry.
    now = datetime(2027, 1, 2, 12, tzinfo=timezone.utc)


    # TC17 Mary attempts to like the expired Health post.
    response = client.put(
        f"/posts/{nestor_post['post_id']}/reaction",
        headers={"Authorization": f"Bearer {mary_token}"},
        json={"value": "like"}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Post has expired"}

    # Test that expired posts reject new comments.
    response = client.post(
        f"/posts/{nestor_post['post_id']}/comments",
        headers={"Authorization": f"Bearer {mary_token}"},
        json={"body": "Another great post!"}
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Post has expired"}

    # TC18 Test the expired Health post remains readable.
    response = client.get(
        f"/posts/{nestor_post['post_id']}",
        headers={"Authorization": f"Bearer {mary_token}"}
    )

    assert response.status_code == 200

    post = response.json()
    assert post["post_id"] == nestor_post["post_id"]
    assert post["status"] == "Expired"
    assert post["likes"] == 0
    assert post["dislikes"] == 0
    assert len(post["comments"]) == 1
    assert post["comments"][0]["body"] == "Great advice!"
    assert post["comments"][0]["user_id"] == mary_post["user_id"]


    #TC19 Test expired-sport for Sport returns empty list when none exist.
    response = client.get(
        "/posts",
        headers={"Authorization": f"Bearer {mary_token}"},
        params={"topic": "Sport", "status": "Expired"}
    )

    assert response.status_code == 200
    assert response.json() == []

    
    # TC20 Test Mary’s post is the most-active Tech post while the relevant Tech posts remain live.
    response = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {mary_token}"}
    )

    assert response.status_code == 200

    posts = response.json()
    assert len(posts) == 1
    assert posts[0]["post_id"] == mary_post["post_id"]
    assert posts[0]["status"] == "Live"
    assert posts[0]["likes"] == 2
    assert posts[0]["dislikes"] == 1

    