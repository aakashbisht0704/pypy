FROM python:3.9

# Create non-root user
RUN useradd -m -u 1000 user
USER user
ENV PATH="/home/user/.local/bin:$PATH"

# Set workdir
WORKDIR /app

# Install dependencies
COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade -r requirements.txt

# Copy project files
COPY --chown=user . .

# Hugging Face Spaces expects the service to listen on port 7860
EXPOSE 7860

# Run FastAPI app (api.py contains "app = FastAPI()")
CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "7860"]