FROM python:3.13
WORKDIR /user/local/app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py ./
COPY templates ./templates

# Add a non-root user and switch to it
RUN useradd -m appuser
USER appuser

# Add a health check to verify the app is running
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 CMD curl -f http://localhost:5000/ || exit 1

EXPOSE 5000
CMD ["python", "app.py"]