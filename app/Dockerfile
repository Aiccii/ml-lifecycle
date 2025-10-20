# Use Python 3.10 slim image
FROM python:3.10-slim

# Set working directory
WORKDIR /app

# Copy the entire project (needed for models/ and src/)
COPY .. /app

# Install dependencies from app/requirements.txt
RUN pip install --no-cache-dir -r app/requirements.txt

# Expose the port FastAPI will run on
EXPOSE 8000

# Run uvicorn using python -m syntax
CMD ["python", "-m", "uvicorn", "app.app:app", "--host", "0.0.0.0", "--port", "8000"]
