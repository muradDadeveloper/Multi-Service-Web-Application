from flask import Flask, render_template, jsonify, request
import redis
from redis.connection import ConnectionPool
import json
from datetime import datetime
import os

app = Flask(__name__)

# Redis connection configuration
REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
REDIS_DB = int(os.getenv('REDIS_DB', 0))

# Create connection pool with retry logic and lazy initialization
connection_pool = None
redis_client = None

def init_connection_pool():
    """Initialize connection pool"""
    global connection_pool
    if connection_pool is None:
        try:
            connection_pool = redis.ConnectionPool(
                host=REDIS_HOST,
                port=REDIS_PORT,
                db=REDIS_DB,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_keepalive=True,
                max_connections=10
            )
            print(f"✓ Redis connection pool created for {REDIS_HOST}:{REDIS_PORT}")
        except Exception as e:
            print(f"Error creating connection pool: {e}")
            raise
    return connection_pool

def get_redis_client():
    """Get Redis client with lazy connection"""
    global redis_client
    if redis_client is None:
        try:
            pool = init_connection_pool()
            redis_client = redis.Redis(connection_pool=pool)
            # Test connection
            redis_client.ping()
            print(f"✓ Connected to Redis at {REDIS_HOST}:{REDIS_PORT}")
        except Exception as e:
            print(f"Warning: Could not connect to Redis: {e}")
            print("App will attempt reconnection on each request...")
            # Return a client anyway, it will try to reconnect
            pool = init_connection_pool()
            redis_client = redis.Redis(connection_pool=pool)
    
    return redis_client

TODOS_KEY = 'todos'
TODOS_COUNTER = 'todos:counter'
HIT_COUNTER_KEY = 'app:hit_counter'

def increment_hit_counter():
    """Increment the app hit counter"""
    try:
        r = get_redis_client()
        return int(r.incr(HIT_COUNTER_KEY))
    except Exception as e:
        print(f"Error incrementing hit counter: {e}")
        return 0

def get_hit_count():
    """Get the current hit counter value"""
    try:
        r = get_redis_client()
        count = r.get(HIT_COUNTER_KEY)
        return int(count) if count else 0
    except Exception as e:
        print(f"Error getting hit count: {e}")
        return 0

def get_todos():
    """Get all todos from Redis"""
    try:
        r = get_redis_client()
        todos_data = r.get(TODOS_KEY)
        print(f"Retrieved from Redis: {todos_data[:100] if todos_data else 'None'}...")
        if todos_data:
            todos = json.loads(todos_data)
            print(f"✓ Loaded {len(todos)} todos from Redis")
            return todos
        print("✓ No todos in Redis yet")
        return []
    except Exception as e:
        print(f"Error loading todos: {e}")
        return []

def save_todos(todos):
    """Save todos to Redis"""
    try:
        r = get_redis_client()
        json_data = json.dumps(todos)
        r.set(TODOS_KEY, json_data)
        print(f"✓ Saved {len(todos)} todos to Redis")
    except Exception as e:
        print(f"Error saving todos: {e}")

def get_next_id():
    """Get the next available ID from Redis counter"""
    try:
        r = get_redis_client()
        return int(r.incr(TODOS_COUNTER))
    except Exception as e:
        print(f"Error getting next ID: {e}")
        # Fallback: get from existing todos
        todos = get_todos()
        if not todos:
            return 1
        return max(todo['id'] for todo in todos) + 1

@app.route('/')
def home():
    increment_hit_counter()
    return render_template('index.html')

@app.route('/api/hit-count', methods=['GET'])
def get_hit_counter():
    """Get current hit count"""
    count = get_hit_count()
    return jsonify({
        'hits': count,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/todos', methods=['GET'])
def list_todos():
    """Get all todos"""
    todos = get_todos()
    return jsonify(todos)

@app.route('/api/todos', methods=['POST'])
def add_todo():
    """Add a new todo"""
    data = request.get_json()
    todos = get_todos()
    
    new_todo = {
        'id': get_next_id(),
        'title': data.get('title', ''),
        'description': data.get('description', ''),
        'completed': False,
        'created_at': datetime.now().isoformat(),
        'priority': data.get('priority', 'medium')
    }
    
    todos.append(new_todo)
    save_todos(todos)
    
    return jsonify(new_todo), 201

@app.route('/api/todos/<int:todo_id>', methods=['PUT'])
def update_todo(todo_id):
    """Update a todo"""
    data = request.get_json()
    todos = get_todos()
    
    for todo in todos:
        if todo['id'] == todo_id:
            todo.update(data)
            todo['updated_at'] = datetime.now().isoformat()
            save_todos(todos)
            return jsonify(todo)
    
    return jsonify({'error': 'Todo not found'}), 404

@app.route('/api/todos/<int:todo_id>', methods=['DELETE'])
def delete_todo(todo_id):
    """Delete a todo"""
    todos = get_todos()
    todos = [todo for todo in todos if todo['id'] != todo_id]
    save_todos(todos)
    
    return jsonify({'success': True})

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        r = get_redis_client()
        r.ping()
        return jsonify({
            'status': 'healthy',
            'redis': 'connected',
            'timestamp': datetime.now().isoformat()
        }), 200
    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'redis': 'disconnected',
            'error': str(e),
            'timestamp': datetime.now().isoformat()
        }), 503

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=os.getenv('FLASK_ENV') == 'development')
