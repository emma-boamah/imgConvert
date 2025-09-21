try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass  # HEIF support not available
import img2pdf
import zipfile
import zipstream
import base64
from PIL import Image, ImageOps, UnidentifiedImageError, features
from io import BytesIO
from django.http import JsonResponse
from slugify import slugify
from tempfile import TemporaryFile
from django.http import FileResponse
from .models import ConversionLog
from django.conf import settings
from django.http import HttpResponse, HttpRequest, StreamingHttpResponse
from django.shortcuts import render
from django.utils.text import slugify
from .services import convert_image_bytes, HEIF_SUPPORTED, FORMAT_MAP
from .templatetags.adsense_tags import *
from apps.admin_panel.models import AdSenseSettings

def index(request: HttpRequest):
    # Supported output formats; AVIF will gracefully fall back if not supported at runtime
    formats = [
        {"value": "webp", "label": "WEBP (small, modern)"},
        {"value": "jpeg", "label": "JPG (widely supported)"},
        {"value": "png", "label": "PNG (lossless)"},
        {"value": "avif", "label": "AVIF (best compression, if supported)"},
        {"value": "pdf", "label": "PDF (Document Format)"},
        {"value": "svg", "label": "SVG (Vector Format)"},
        {"value": "heif", "label": "HEIF(Apple format)"},
        {"value": "gif", "label": "GIF (animated supported)"},
    ]
    from apps.admin_panel.models import TipOfTheDay
    tips = list(TipOfTheDay.objects.filter(is_active=True).order_by('-updated_at').values('text'))
    return render(request, "converter/index.html", {
        "formats": formats,
        "heif_supported": HEIF_SUPPORTED,
        "tips": tips,
        "tip_of_the_day": tips[0]['text'] if tips else "",
    })
    

def download_zip_tempfile(request):
    i = 0
    converted_images = []
    total_size = 0
    while True:
        data = request.session.get(f'converted_image_{i}')
        if not data:
            break

        ext = request.session.get(f'converted_image_{i}_ext')
        name = request.session.get(f'converted_image_{i}_name', f'image_{i}')
        total_size += len(base64.b64decode(data))

        converted_images.append({
            'data': data,
            'ext': ext,
            'name': name,
            'index': i
        })
        i += 1

    if not converted_images:
        return HttpResponse("No images to download", status=404)

    tmp = TemporaryFile()
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zip_file:
        for img in converted_images:
            binary_data = base64.b64decode(img['data'])
            base_name = slugify(img['name'].rsplit(".", 1)[0]) or f"converted-image-{img['index']}"
            filename = f"{base_name}.{img['ext']}"
            zip_file.writestr(filename, binary_data)

    tmp.seek(0)

    # Log conversion
    ip, agent = get_client_info(request)
    ConversionLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_id=request.session.session_key or "",
        num_files=len(converted_images),
        total_size=total_size,
        ip_address=ip,
        user_agent=agent,
    )

    return FileResponse(tmp, content_type='application/zip', as_attachment=True, filename="converted-images.zip")

def download_zip_stream(request):
    i = 0
    converted_images = []
    total_size = 0
    while True:
        data = request.session.get(f'converted_image_{i}')
        if not data:
            break

        ext = request.session.get(f'converted_image_{i}_ext')
        name = request.session.get(f'converted_image_{i}_name', f'image_{i}')
        binary_data = base64.b64decode(data)
        total_size += len(binary_data)

        converted_images.append({
            'data': binary_data,  # store decoded directly for streaming
            'ext': ext,
            'name': name,
            'index': i
        })
        i += 1

    if not converted_images:
        return HttpResponse("No images to download", status=404)

    z = zipstream.ZipFile(mode='w', compression=zipstream.ZIP_DEFLATED)
    for img in converted_images:
        base_name = slugify(img['name'].rsplit(".", 1)[0]) or f"converted-image-{img['index']}"
        filename = f"{base_name}.{img['ext']}"
        z.writestr(filename, img['data'])

    # Log conversion
    ConversionLog.objects.create(
        user=request.user if request.user.is_authenticated else None,
        session_id=request.session.session_key or "",
        num_files=len(converted_images),
        total_size=total_size,
    )

    response = StreamingHttpResponse(z, content_type='application/zip')
    response['Content-Disposition'] = 'attachment; filename="converted-images.zip"'
    return response

# Utility to extract client info
def get_client_info(request: HttpRequest):
    ip = request.META.get("HTTP_X_FORWARDED_FOR")
    if ip:
        ip = ip.split(",")[0].strip()
    else:
        ip = request.META.get("REMOTE_ADDR", "")

    user_agent = request.META.get("HTTP_USER_AGENT", "")
    return ip, user_agent


def convert_image(request: HttpRequest):
    if request.method != "POST":
        return HttpResponse("Method not allowed", status=405)

    images = request.FILES.getlist("images")
    if not images:
        return HttpResponse("No images uploaded.", status=400)
    if len(images) > 10:
        return HttpResponse("You can convert up to 10 images at a time.", status=400)

    out_format_key = request.POST.get("format", "webp").lower()
    quality = request.POST.get("quality")
    quality = int(quality) if quality else None
    width = request.POST.get("width")
    height = request.POST.get("height")
    lock_aspect = request.POST.get("lock_aspect") == "on"
    w = int(width) if width else None
    h = int(height) if height else None

    # Handle special formats that return a single file response
    if out_format_key == "heif":
        if not HEIF_SUPPORTED:
            return HttpResponse(
                "HEIF conversion is not supported on this server. "
                "The required HEIF encoder is not available.",
                status=415
            )
        # For HEIF, process only the first image and return it directly
        return convert_to_heif(images[0])
    
    if out_format_key == "pdf":
        # For PDF, process only the first image and return it directly
        return convert_to_pdf(images[0], quality, w, h, lock_aspect)

    # For all other formats, process all images and return JSON with previews
    previews = []
    import base64
    for idx, file in enumerate(images):
        data, mime, ext, (w2, h2) = convert_image_bytes(
            file.read(),
            out_format_key=out_format_key,
            quality=quality,
            target_w=w,
            target_h=h,
            lock_aspect=lock_aspect,
        )
        # Store each image in session with unique key
        session_key = f'converted_image_{idx}'
        request.session[session_key] = base64.b64encode(data).decode('utf-8')
        request.session[f'{session_key}_mime'] = mime
        request.session[f'{session_key}_ext'] = ext
        request.session[f'{session_key}_size'] = f"{w2}x{h2}"
        previews.append({
            "preview_url": f"/preview/?idx={idx}",
            "mime": mime,
            "ext": ext,
            "size": f"{w2}x{h2}"
        })
    
    from django.http import JsonResponse
    return JsonResponse({"previews": previews})

# New endpoint to serve preview image
def preview_image(request: HttpRequest):
    import base64
    idx = request.GET.get('idx', '0')
    data = request.session.get(f'converted_image_{idx}')
    mime = request.session.get(f'converted_image_{idx}_mime')
    ext = request.session.get(f'converted_image_{idx}_ext')
    if not data or not mime:
        return HttpResponse("No preview available", status=404)
    raw = base64.b64decode(data)
    resp = HttpResponse(raw, content_type=mime)
    if request.GET.get('download') == '1':
        filename = f"converted-image-{idx}.{ext or 'img'}"
        resp["Content-Disposition"] = f'attachment; filename="{filename}"'
    return resp

from django.http import JsonResponse

def clear_converted_images(request):
    """Clear all converted images from session"""
    keys_to_remove = [key for key in request.session.keys() if key.startswith("converted_image_")]

    for key in keys_to_remove:
        request.session.pop(key, None)  # safer than del

    return JsonResponse({"status": "success", "cleared": len(keys_to_remove)})


# New endpoint to download converted image
def download_converted_image(request: HttpRequest):
    import base64
    data = request.session.get('converted_image')
    mime = request.session.get('converted_image_mime')
    ext = request.session.get('converted_image_ext')
    if not data or not mime or not ext:
        return HttpResponse("No image to download", status=404)
    raw = base64.b64decode(data)
    resp = HttpResponse(raw, content_type=mime)
    resp["Content-Disposition"] = f'attachment; filename="converted-image.{ext}"'
    return resp

def convert_to_pdf(file, quality, width, height, lock_aspect):
    try:
        # Process image
        with Image.open(file) as img:
            img = ImageOps.exif_transpose(img)
            
            # Resize if needed
            if width or height:
                img = resize_image(img, width, height, lock_aspect)
            
            # Convert to RGB if needed (PDF requires RGB)
            if img.mode != 'RGB':
                img = img.convert('RGB')
            
            # Create PDF
            pdf_bytes = BytesIO()
            img.save(pdf_bytes, format="JPEG", quality=quality or 85)
            pdf_bytes.seek(0)
            
            # Convert to PDF
            pdf_data = img2pdf.convert(pdf_bytes.getvalue())
            
            # Prepare response
            base = slugify(file.name.rsplit(".", 1)[0]) or "converted"
            resp = HttpResponse(pdf_data, content_type='application/pdf')
            resp['Content-Disposition'] = f'attachment; filename="{base}.pdf"'
            return resp
            
    except Exception as e:
        return HttpResponse(f"PDF conversion error: {str(e)}", status=500)

def convert_to_heif(file):
    """Convert uploaded file to HEIF format"""
    try:
        with Image.open(file) as img:
            # Process image with EXIF orientation
            img = ImageOps.exif_transpose(img)
            
            # Convert to RGB if needed
            if img.mode != "RGB":
                img = img.convert("RGB")
            
            # Convert to HEIF with quality parameter
            buffer = BytesIO()
            img.save(buffer, format="HEIF", quality=85)  # Explicit format
            
            # Prepare response
            base = slugify(file.name.rsplit(".", 1)[0]) or "converted"
            resp = HttpResponse(buffer.getvalue(), content_type='image/heif')
            resp['Content-Disposition'] = f'attachment; filename="{base}.heif"'
            return resp
            
    except UnidentifiedImageError:
        return HttpResponse("Unsupported image format", status=415)
    except Exception as e:
        # Add detailed error logging
        import traceback
        print(f"HEIF conversion error: {str(e)}\n{traceback.format_exc()}")
        return HttpResponse(f"HEIF conversion error: {str(e)}", status=500)
    
def resize_image(img, target_w, target_h, lock_aspect):
    """Resize image while maintaining aspect ratio if locked"""
    w, h = img.size

    if not target_w and not target_h:
        return img
        
    if lock_aspect:
        if target_w and not target_h:
            target_h = round(h * (target_w / w))
        elif target_h and not target_w:
            target_w = round(w * (target_h / h))
            
    target_w = max(1, int(target_w or w))
    target_h = max(1, int(target_h or h))

    if (target_w, target_h) == (w, h):
        return img
        
    return img.resize((target_w, target_h), Image.LANCZOS)

def test_heif_support(request):
    """Endpoint to verify HEIF support"""
    try:
        from PIL import features
        import pillow_heif
        
        # Check features
        heif_decoder = features.check("heif_dec")
        heif_encoder = features.check("heif_enc")
        
        # Create test image
        img = Image.new('RGB', (100, 100), color='red')
        buffer = BytesIO()
        try:
            img.save(buffer, format="HEIF")
            conversion_works = True
        except Exception as e:
            conversion_works = False
            error_msg = str(e)
        
        # Get version info
        pillow_version = Image.__version__
        pillow_heif_version = pillow_heif.__version__ if 'pillow_heif' in locals() else "Not installed"
        
        # Build response
        response = f"""
        <h2>HEIF Support Test</h2>
        <p><strong>Pillow Version:</strong> {pillow_version}</p>
        <p><strong>Pillow-HEIF Version:</strong> {pillow_heif_version}</p>
        <p><strong>HEIF Decoder:</strong> {heif_decoder}</p>
        <p><strong>HEIF Encoder:</strong> {heif_encoder}</p>
        <p><strong>Conversion Test:</strong> {conversion_works}</p>
        """
        
        if not conversion_works:
            response += f"<p><strong>Error:</strong> {error_msg}</p>"
            
        return HttpResponse(response, content_type="text/html")
    except Exception as e:
        return HttpResponse(f"HEIF test failed: {str(e)}", status=500)
    
def ads_txt(request):
    """Serve ads.txt file for AdSense compliance"""
    config = AdSenseSettings.get_config()
    
    if not config.ads_txt_content:
        return HttpResponse("", content_type="text/plain", status=404)
    
    response = HttpResponse(config.ads_txt_content, content_type="text/plain")
    response['Cache-Control'] = 'public, max-age=86400'  # Cache for 24 hours
    return response

# --------- Content pages for AdSense compliance ---------

BLOG_ARTICLES = [
    {
        "slug": "best-practices-image-compression",
        "title": "Best Practices for Image Compression",
        "template": "blog/best_practices_image_compression.html",
        "summary": "Learn how to reduce image size without sacrificing quality using the right formats, quality settings, and resizing.",
    },
    {
        "slug": "understanding-image-formats-jpg-png-webp-avif",
        "title": "Understanding JPG vs PNG vs WEBP vs AVIF",
        "template": "blog/understanding_image_formats.html",
        "summary": "A practical guide to when to use each format, transparency support, and compression trade-offs.",
    },
    {
        "slug": "when-to-resize-images-and-how-it-affects-quality",
        "title": "When to Resize Images and How It Affects Quality",
        "template": "blog/when_to_resize_images.html",
        "summary": "Resizing essentials: aspect ratio, pixel density, and platform-specific recommendations.",
    },
]

from apps.admin_panel.models import TipOfTheDay

def blog_index(request: HttpRequest):
    tip = TipOfTheDay.get_tip()
    return render(request, "blog/index.html", {"articles": BLOG_ARTICLES, "tip_of_the_day": tip})

def blog_article(request: HttpRequest, slug: str):
    article = next((a for a in BLOG_ARTICLES if a["slug"] == slug), None)
    if not article:
        return HttpResponse("Article not found", status=404)
    return render(request, article["template"], {"article": article})

def how_it_works(request: HttpRequest):
    return render(request, "converter/how_it_works.html")

def privacy(request: HttpRequest):
    return render(request, "legal/privacy.html")

def terms(request: HttpRequest):
    return render(request, "legal/terms.html")
