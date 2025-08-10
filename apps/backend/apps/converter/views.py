try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass  # HEIC support not available
import img2pdf
from PIL import Image, ImageOps, UnidentifiedImageError
from io import BytesIO
from django.conf import settings
from django.http import HttpResponse, HttpRequest
from django.shortcuts import render
from django.utils.text import slugify


from .services import convert_image_bytes

def index(request: HttpRequest):
    # Supported output formats; AVIF will gracefully fall back if not supported at runtime
    formats = [
        {"value": "webp", "label": "WEBP (small, modern)"},
        {"value": "jpeg", "label": "JPG (widely supported)"},
        {"value": "png", "label": "PNG (lossless)"},
        {"value": "avif", "label": "AVIF (best compression, if supported)"},
        {"value": "pdf", "label": "PDF (Document Format)"},
        {"value": "svg", "label": "SVG (Vector Format)"},
        {"value": "heic", "label": "HEIC(Apple format)"},
    ]
    return render(request, "converter/index.html", {"formats": formats})

def convert_image(request: HttpRequest):
    if request.method != "POST":
        return HttpResponse("Method not allowed", status=405)

    file = request.FILES.get("image")
    if not file:
        return HttpResponse("No image uploaded.", status=400)
    
    # Handle HEIC conversion requests
    out_format_key = request.POST.get("format", "webp")
    if out_format_key == "heic":
        return convert_to_heic(file)

    out_format_key = request.POST.get("format", "webp")
    quality = request.POST.get("quality")
    quality = int(quality) if quality else None
    width = request.POST.get("width")
    height = request.POST.get("height")
    lock_aspect = request.POST.get("lock_aspect") == "on"

    w = int(width) if width else None
    h = int(height) if height else None
    
    # Check if PDF conversion requested
    if out_format_key == "pdf":
        return convert_to_pdf(file, quality, w, h, lock_aspect)

    data, mime, ext, (w2, h2) = convert_image_bytes(
        file.read(),
        out_format_key=out_format_key,
        quality=quality,
        target_w=w,
        target_h=h,
        lock_aspect=lock_aspect,
    )

    base = slugify(file.name.rsplit(".", 1)[0]) or "converted-image"
    resp = HttpResponse(data, content_type=mime)
    resp["Content-Disposition"] = f'attachment; filename="{base}.{ext}"'
    resp["X-Image-Size"] = f"{w2}x{h2}"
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

def convert_to_heic(file):
    """Convert uploaded file to HEIC format"""
    try:
        with Image.open(file) as img:
            # Process image with EXIF orientation
            img = ImageOps.exif_transpose(img)
            
            # Convert to RGB if needed
            if img.mode != "RGB":
                img = img.convert("RGB")
            
            # Convert to HEIC with quality parameter
            buffer = BytesIO()
            img.save(buffer, format="HEIC", quality=85)  # Explicit format
            
            # Prepare response
            base = slugify(file.name.rsplit(".", 1)[0]) or "converted"
            resp = HttpResponse(buffer.getvalue(), content_type='image/heic')
            resp['Content-Disposition'] = f'attachment; filename="{base}.heic"'
            return resp
            
    except UnidentifiedImageError:
        return HttpResponse("Unsupported image format", status=415)
    except Exception as e:
        # Add detailed error logging
        import traceback
        print(f"HEIC conversion error: {str(e)}\n{traceback.format_exc()}")
        return HttpResponse(f"HEIC conversion error: {str(e)}", status=500)
    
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

def test_heic_support(request):
    """Endpoint to verify HEIC support"""
    try:
        from PIL import features
        import pillow_heif
        
        # Check features
        heic_decoder = features.check("heif_dec")
        heic_encoder = features.check("heif_enc")
        
        # Create test image
        img = Image.new('RGB', (100, 100), color='red')
        buffer = BytesIO()
        try:
            img.save(buffer, format="HEIC")
            conversion_works = True
        except Exception as e:
            conversion_works = False
            error_msg = str(e)
        
        # Get version info
        pillow_version = Image.__version__
        pillow_heif_version = pillow_heif.__version__ if 'pillow_heif' in locals() else "Not installed"
        
        # Build response
        response = f"""
        <h2>HEIC Support Test</h2>
        <p><strong>Pillow Version:</strong> {pillow_version}</p>
        <p><strong>Pillow-HEIF Version:</strong> {pillow_heif_version}</p>
        <p><strong>HEIC Decoder:</strong> {heic_decoder}</p>
        <p><strong>HEIC Encoder:</strong> {heic_encoder}</p>
        <p><strong>Conversion Test:</strong> {conversion_works}</p>
        """
        
        if not conversion_works:
            response += f"<p><strong>Error:</strong> {error_msg}</p>"
            
        return HttpResponse(response, content_type="text/html")
    except Exception as e:
        return HttpResponse(f"HEIC test failed: {str(e)}", status=500)