from app import models
from app.database import SessionLocal, engine

# Create all tables described by the models.
# If the table does not exist yet, this line creates it.
models.Base.metadata.create_all(bind=engine)

# Open a database session.
# We use this session to add, query, commit, and close database work.
db = SessionLocal()

# Define the four permitted discussion topics.
try:
    topics = ["Politics", "Health", "Sport", "Tech"]
    for topic in topics:
        # Check by topic name first so running seed.py twice does not add duplicates.
        existing_topic = (
            db.query(models.Topic)
            .filter(models.Topic.name == topic)
            .first()
        )

        if existing_topic is None:
            db.add(models.Topic(name=topic))

    # commit() saves the pending inserts to piazza.db
    db.commit()

    print("Database created and topics checked.")

# Closes the session when database work is complete.    
finally:
    db.close()            