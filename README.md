# Multi-Service Web Application  (The "Docker Compose" Classic)

## Project Overview
This project demonstrates a foundational understanding of containerization and orchestration using Docker and Docker Compose. The application consists of three main services:

1. **Python/Flask Application**: A simple web application with a Redis-based hit counter.
2. **Redis**: A caching layer to store and increment the hit counter.
3. **Nginx**: A reverse proxy to route requests and serve static files directly.

## Features
- **Efficient Dockerfiles**: The Flask application is containerized using a minimal and efficient Dockerfile.
- **Docker Compose Orchestration**: All services are defined and orchestrated using a `docker-compose.yml` file.
- **Container Networking**: The Flask app communicates seamlessly with the Redis container.
- **Data Persistence**: Redis data is persisted using Docker volumes.
- **Reverse Proxy**: Nginx is configured to route requests to the Flask app and serve static files directly.
- **Hit Counter**: The Flask app includes a Redis-based hit counter to track website visits.

## Project Structure
```
Flask Docker App/
├── app.py                # Flask application code
├── compose.yaml          # Docker Compose configuration
├── Dockerfile            # Dockerfile for Flask app
├── nginx.conf            # Nginx configuration
├── requirements.txt      # Python dependencies
├── static/
│   └── style.css         # Static CSS file
├── templates/
│   └── index.html        # HTML template for the web app
└── .gitignore            # Git ignore rules
```

## How to Run
1. **Build and Start Services**:
   ```bash
   docker-compose up --build
   ```

2. **Access the Application**:
   - Open your browser and navigate to `http://localhost:5000`.

3. **Stop Services**:
   ```bash
   docker-compose down
   ```

## Requirements Fulfilled
This project meets the following requirements:

1. **Efficient Dockerfiles**:
   - The `Dockerfile` uses a minimal Python base image and includes best practices like non-root users and health checks.

2. **Docker Compose**:
   - The `compose.yaml` file defines all services, networks, and volumes.

3. **Container Networking**:
   - The Flask app communicates with Redis using the service name as the hostname.

4. **Data Persistence**:
   - Redis data is persisted using a named Docker volume.

5. **Reverse Proxy**:
   - Nginx is configured to route requests to the Flask app and serve static files directly.

6. **Hit Counter**:
   - The Flask app includes a Redis-based hit counter to track website visits.

## Next Steps
- Add more features to the Flask app, such as user authentication or additional endpoints.
- Implement CI/CD pipelines for automated testing and deployment.
- Explore scaling the application using Docker Swarm or Kubernetes.

---

This project is a foundational step in mastering Docker and Docker Compose. It showcases the ability to containerize, orchestrate, and optimize a multi-service application.