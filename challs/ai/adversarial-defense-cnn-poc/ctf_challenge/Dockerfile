FROM python:3.9-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY server.py .
RUN mkdir -p clean_models

# The model should be mounted or copied during deployment
# COPY clean_models/clean_model.pth ./clean_models/

# Expose port
EXPOSE 5000

# Set flag as environment variable (override at runtime)
ENV FLAG="flag{adv3rs4r1al_m4st3r_1337}"

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5000/health')"

# Run server with gunicorn for production
RUN pip install gunicorn

CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--timeout", "120", "server:app"]
