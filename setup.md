# DeckForge Core - Database Setup Guide

This guide explains how to set up and use the relational and non-relational database operations provided by the `deckforge-core` library.

## 1. Installation

Ensure you have the required dependencies installed. These are listed in `pyproject.toml`:

```bash
pip install sqlalchemy pymysql psycopg2-binary pymongo redis
```

## 2. Relational Database (MySQL, PostgreSQL, SQLite)

The library uses SQLAlchemy for relational databases.

### Creating a Model

Define your models by inheriting from `Base`:

```python
from sqlalchemy import Column, Integer, String
from deckforge_lib.database.base import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String)
```

### Initializing and Using Repository

```python
from deckforge_lib.database.session import get_engine, get_db_session
from deckforge_lib.database.repository import BaseRepository

# 1. Create Engine
engine = get_engine("sqlite:///./local.db") # Or MySQL/Postgres URL

# 2. Create Tables (Initial Setup)
from deckforge_lib.database.base import Base
Base.metadata.create_all(bind=engine)

# 3. Use Repository
repo = BaseRepository(User)
db_gen = get_db_session(engine)
db = next(db_gen)

# CRUD Ops
new_user = User(username="test_user")
repo.create(db, obj_in=new_user)
user = repo.get(db, id=1)
```

## 3. Non-Relational Databases

### MongoDB

```python
from deckforge_lib.database.mongodb_service import MongoDBService

mongo = MongoDBService(
    connection_url="mongodb://localhost:27017",
    db_name="deckforge"
)

# Insert
id = mongo.insert_one("collections", {"name": "test"})
# Find
doc = mongo.find_one("collections", {"name": "test"})
```

### Redis

```python
from deckforge_lib.database.redis_service import RedisService

redis = RedisService(host='localhost', port=6379)

# Standard Key-Value
redis.set("key", "value", expire_seconds=3600)
val = redis.get("key")

# Hash set
redis.hset("user_session", "id_123", {"status": "active"})
```

## Connection String Examples

| Database       | Connection URL Format                        |
| :------------- | :------------------------------------------- |
| **SQLite**     | `sqlite:///./filename.db`                    |
| **MySQL**      | `mysql+pymysql://user:pass@host:port/dbname` |
| **PostgreSQL** | `postgresql://user:pass@host:port/dbname`    |
| **MongoDB**    | `mongodb://user:pass@host:port/`             |
| **Redis**      | Use `host`, `port`, and `password` arguments |

## 4. Queue Messaging (RabbitMQ)

The library provides a `RabbitMQService` for robust message queueing.

### Configuration
You initialize the service with host, port, and credentials:

```python
from deckforge_lib.queue.rabbitmq_service import RabbitMQService

mq = RabbitMQService(
    host="localhost",
    port=5672,
    username="user",
    password="password",
    service_name="TestService"
)
```

### Publisher Example
```python
# Publish a message to a specific queue
mq.publish(
    queue_name="task_queue",
    message={"task_id": 123, "action": "generate_report"}
)
```

### Consumer Example
```python
def process_message(message, delivery_tag):
    print(f"Received: {message}")
    # After processing, acknowledge it
    mq.ack(delivery_tag)

# This will start a blocking loop
mq.consume(
    queue_name="task_queue",
    callback=process_message
)
```

### Methods Summary
- `publish(queue_name, message)`: Sends a JSON dictionary to the queue.
- `consume(queue_name, callback)`: Starts listening for messages. Callback receives `(message_dict, delivery_tag)`.
- `ack(delivery_tag)`: Confirms message processing is complete.
- `nack(delivery_tag, requeue)`: Rejects a message.
