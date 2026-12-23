
# Use Python as the base image
FROM python:3.12-slim AS builder

# Prevent Python from generating unnecessary files
ENV PYTHONDONTWRITEBYTECODE=1

# Display Python logs immediately
ENV PYTHONUNBUFFERED=1

# Set the working directory
WORKDIR /app

# Copy dependency file
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY app.py .

# Copy HTML templates
COPY templates ./templates

COPY --from=
# Expose application port
EXPOSE 5000

# Start Flask application
CMD ["python", "app.py"]
