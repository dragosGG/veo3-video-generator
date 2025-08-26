FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy app files
COPY . .

# Create directories for videos
RUN mkdir -p generated_videos generated_sequences

# Expose port
EXPOSE 8081

# Run the app
CMD ["python", "app.py"]