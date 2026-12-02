FROM python:3.12-slim

# Prevent Python from writing .pyc files and ensure logs are output immediately
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

# Copy application files into the container
COPY . .

# Uncomment the two lines below if you add a requirements.txt file later
# COPY requirements.txt .
# RUN pip install --no-cache-dir -r requirements.txt

# Expose a port (uncomment and adjust if this is a web app, e.g., Flask/FastAPI)
# EXPOSE 8000

# Run the main application
CMD ["python", "main.py"]