FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Pillow build deps
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    # Image processing libraries
    libjpeg-dev \
    zlib1g-dev \
    libpng-dev \
    libwebp-dev \
    libopenjp2-7-dev \
    libtiff-dev \
    libraqm-dev \
    # HEIC support
    libheif-dev \
    libde265-dev \
    libx265-dev \
    libaom-dev \    
    libdav1d-dev \
    # Cairo for SVG support
    libcairo2-dev \
    libgdk-pixbuf-xlib-2.0-dev \
    libffi-dev \
    # HEIC encoder tools
    heif-gdk-pixbuf \
    libheif-examples \
    # Clean up
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

# Collect static files for WhiteNoise (Manifest storage)
RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]