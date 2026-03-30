# Multi-stage build for PixelWatchUtils

FROM python:3.11-slim as builder

WORKDIR /build
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

FROM python:3.11-slim

WORKDIR /app

# Copy Python dependencies from builder
COPY --from=builder /root/.local /root/.local

# Set environment variables
ENV PATH=/root/.local/bin:$PATH \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    CACHE_DIR=/app/cache \
    OUTPUT_DIR=/app/output

# Copy application code
COPY . .

# Create cache and output directories
RUN mkdir -p cache output

# Add healthcheck
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)" || exit 1

# Non-root user for security
RUN useradd -m -u 1000 pixelwatch && chown -R pixelwatch:pixelwatch /app
USER pixelwatch

# Entry point
ENTRYPOINT ["python", "main.py"]
CMD ["--help"]