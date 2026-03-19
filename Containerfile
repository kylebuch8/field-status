FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY monitor.py run_monitor.py test_email.py ./

# Create a non-root user
RUN useradd -m -u 1000 monitor && \
    chown -R monitor:monitor /app

USER monitor

# Default to continuous monitoring every 15 minutes
CMD ["python", "run_monitor.py"]
