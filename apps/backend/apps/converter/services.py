from io import BytesIO
from typing import Optional, Tuple
import base64
import img2pdf
import cairosvg
import hashlib
from PIL import Image, ImageOps
from django.core.cache import cache
try:
    import pillow_heif
    pillow_heif.register_heif_opener()
except ImportError:
    pass  # HEIC support not available

# Map format keys to (Pillow format, file extension)
FORMAT_MAP = {
    "jpeg": ("JPEG", "jpg"),
    "png": ("PNG", "png"),
    "webp": ("WEBP", "webp"),
    "avif": ("AVIF", "avif"),
    "pdf": ("PDF", "pdf"),
    "svg": ("SVG", "svg"),
    "heic": ("HEIF", "heif"),
}

def process_image(
    file_bytes: bytes,
    target_w: Optional[int] = None,
    target_h: Optional[int] = None,
    lock_aspect: bool = True
) -> Tuple[Image.Image, int, int]:
    """Load, orient, and resize an image with security validation"""
    try:
        # First try standard verification for known formats
        with Image.open(BytesIO(file_bytes)) as img:
            try:
                img.verify()  # Works for most formats
            except (AttributeError, NotImplementedError):
                # Formats like HEIC don't support verify
                # We'll do a full load instead
                pass
    except Exception as e:
        raise ValueError(f"Invalid image file: {str(e)}")
    
    # Now open for processing
    with Image.open(BytesIO(file_bytes)) as img:
        img = ImageOps.exif_transpose(img)
        return resize_image(img, target_w, target_h, lock_aspect)

def resize_image(
    img: Image.Image,
    target_w: Optional[int],
    target_h: Optional[int],
    lock_aspect: bool
) -> Tuple[Image.Image, int, int]:
    """Resize image while maintaining aspect ratio if locked"""
    w, h = img.size
    
    # Calculate target dimensions
    if not (target_w or target_h):
        return img, w, h
        
    if lock_aspect:
        if target_w and not target_h:
            target_h = round(h * (target_w / w))
        elif target_h and not target_w:
            target_w = round(w * (target_h / h))
            
    target_w = max(1, int(target_w or w))
    target_h = max(1, int(target_h or h))
    
    # Resize only if needed
    if (target_w, target_h) != (w, h):
        img = img.resize((target_w, target_h), Image.LANCZOS)
        
    return img, target_w, target_h

def convert_image_bytes(
    file_bytes: bytes,
    out_format_key: str,
    quality: Optional[int] = None,
    target_w: Optional[int] = None,
    target_h: Optional[int] = None,
    lock_aspect: bool = True,
    dpi: Optional[int] = None,
    background: Optional[str] = None
) -> Tuple[bytes, str, str, Tuple[int, int]]:
    """Main conversion dispatcher with caching"""
    # Create a digest of the file instead of using the whole content
    file_hash = hashlib.sha256(file_bytes).hexdigest()
    param_str = f"{out_format_key}{quality}{target_w}{target_h}{lock_aspect}{dpi}{background}"
    cache_key = hashlib.sha256((file_hash + param_str).encode('utf-8')).hexdigest()
    
    # Check cache
    try:
        if cached := cache.get(cache_key):
            return cached
    except Exception as e:
        print(f"Cache error: {e}")  # Or use proper logging
    
    format_key = out_format_key if out_format_key in FORMAT_MAP else "webp"
    
    try:
        if format_key == "pdf":
            result = convert_to_pdf(
                file_bytes, quality, target_w, target_h, lock_aspect, dpi, background
            )
        elif format_key == "svg":
            result = convert_to_svg(
                file_bytes, target_w, target_h, lock_aspect, dpi, background
            )
        else:
            result = convert_standard_image(
                file_bytes, format_key, quality, target_w, target_h, lock_aspect, background
            )
        
        # Cache result with 1-hour expiration
        cache.set(cache_key, result, timeout=3600)
        return result
    except Exception as e:
        raise RuntimeError(f"Conversion error: {str(e)}")

def convert_standard_image(
    file_bytes: bytes,
    format_key: str,
    quality: Optional[int],
    target_w: Optional[int],
    target_h: Optional[int],
    lock_aspect: bool,
    background: Optional[str] = None
) -> Tuple[bytes, str, str, Tuple[int, int]]:
    fmt, ext = FORMAT_MAP[format_key]
    
    img, w, h = process_image(file_bytes, target_w, target_h, lock_aspect)
    
    # Handle unsupported HEIC
    if fmt == "HEIF" and not HEIF_SUPPORTED:
        return convert_standard_image(
            file_bytes, "webp", quality, target_w, target_h, lock_aspect, background
        )
    
    # Special handling for HEIC format
    if fmt == "HEIF":
        # HEIC requires RGB mode
        if img.mode != "RGB":
            img = img.convert("RGB")
        
        # HEIC doesn't support transparency - apply background
        if img.mode in ('RGBA', 'LA', 'P'):
            bg_color = background or (255, 255, 255)
            bg_img = Image.new("RGB", img.size, bg_color)
            bg_img.paste(img, mask=img.split()[-1])
            img = bg_img
    else:
        # Existing background handling for other formats
        if background and img.mode in ('RGBA', 'LA', 'P'):
            bg_img = Image.new("RGB", img.size, background)
            bg_img.paste(img, mask=img.split()[-1])
            img = bg_img
        else:
            img = optimize_color_mode(img, fmt)
    
    # Prepare save parameters
    save_kwargs = {}
    if fmt in {"JPEG", "WEBP", "AVIF", "HEIF"} and quality:
        save_kwargs["quality"] = max(1, min(100, quality))
    if fmt == "PNG":
        save_kwargs["optimize"] = True
        
    # Attempt conversion
    try:
        buffer = BytesIO()
        img.save(buffer, format=fmt, **save_kwargs)
        mime = f"image/{ext}" if ext != "jpg" else "image/jpeg"
        # Special MIME type for HEIC
        if fmt == "HEIF":
            mime = "image/heic"
        return buffer.getvalue(), mime, ext, (w, h)
    except Exception as e:
        if format_key != "webp":
            return convert_standard_image(
                file_bytes, "webp", quality, target_w, target_h, lock_aspect, background
            )
        raise RuntimeError(f"Conversion failed: {str(e)}")

def optimize_color_mode(img: Image.Image, fmt: str) -> Image.Image:
    """Optimize color mode for target format"""
    if fmt in {"JPEG", "WEBP", "AVIF"}:
        if img.mode in ("RGBA", "LA", "P"):
            return img.convert("RGB")
    return img

def convert_to_pdf(
    file_bytes: bytes,
    quality: Optional[int],
    target_w: Optional[int],
    target_h: Optional[int],
    lock_aspect: bool,
    dpi: Optional[int] = None,
    background: Optional[str] = None
) -> Tuple[bytes, str, str, Tuple[int, int]]:
    try:
        img, w, h = process_image(file_bytes, target_w, target_h, lock_aspect)
        
        # Apply background if needed
        if background and img.mode in ('RGBA', 'LA', 'P'):
            bg_img = Image.new("RGB", img.size, background)
            bg_img.paste(img, mask=img.split()[-1])
            img = bg_img
        elif img.mode != "RGB":
            img = img.convert("RGB")
            
        # Convert to JPEG with quality
        jpeg_buffer = BytesIO()
        img.save(jpeg_buffer, format="JPEG", quality=quality or 85)
        jpeg_data = jpeg_buffer.getvalue()
        
        # Create PDF with DPI option
        pdf_options = {}
        if dpi:
            pdf_options["dpi"] = dpi
        pdf_data = img2pdf.convert(jpeg_data, **pdf_options)
        
        return pdf_data, "application/pdf", "pdf", (w, h)
    except Exception as e:
        from reportlab.pdfgen import canvas
        buffer = BytesIO()
        c = canvas.Canvas(buffer)
        c.drawString(100, 750, "PDF Conversion Error")
        c.drawString(100, 730, str(e)[:100])
        c.save()
        return buffer.getvalue(), "application/pdf", "error.pdf", (0, 0)

def convert_to_svg(
    file_bytes: bytes,
    target_w: Optional[int],
    target_h: Optional[int],
    lock_aspect: bool,
    dpi: Optional[int] = None,
    background: Optional[str] = None
) -> Tuple[bytes, str, str, Tuple[int, int]]:
    try:
        img, w, h = process_image(file_bytes, target_w, target_h, lock_aspect)
        
        # Apply background if needed
        if background and img.mode in ('RGBA', 'LA', 'P'):
            bg_img = Image.new("RGB", img.size, background)
            bg_img.paste(img, mask=img.split()[-1])
            img = bg_img
        elif img.mode != "RGB":
            img = img.convert("RGB")
            
        # Convert to PNG for Cairo
        png_buffer = BytesIO()
        img.save(png_buffer, format="PNG")
        png_data = png_buffer.getvalue()
        
        # Convert to SVG with DPI option
        svg_options = {}
        if dpi:
            svg_options["dpi"] = dpi
        svg_data = cairosvg.png2svg(png_data=png_data, **svg_options)
        
        return svg_data, "image/svg+xml", "svg", (w, h)
    except Exception:
        return create_svg_with_embedded_image(img, w, h)

def create_svg_with_embedded_image(
    img: Image.Image, 
    width: int, 
    height: int
) -> Tuple[bytes, str, str, Tuple[int, int]]:
    """Create SVG with embedded PNG image"""
    buffer = BytesIO()
    img.save(buffer, format="PNG")
    img_b64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    svg_content = f'''
    <svg xmlns="http://www.w3.org/2000/svg" 
         xmlns:xlink="http://www.w3.org/1999/xlink" 
         width="{width}" 
         height="{height}" 
         viewBox="0 0 {width} {height}">
        <image xlink:href="data:image/png;base64,{img_b64}" 
               width="100%" 
               height="100%" 
               preserveAspectRatio="xMidYMid meet"/>
    </svg>
    '''
    return svg_content.encode(), "image/svg+xml", "svg", (width, height)

def check_heic_support():
    """Verify HEIC encoder is available"""
    try:
        # Create test image
        img = Image.new('RGB', (10, 10), color='red')
        buffer = BytesIO()
        img.save(buffer, format="HEIF")
        return True
    except Exception as e:
        print(f"HEIC support check failed: {str(e)}")
        return False
    
HEIF_SUPPORTED = check_heic_support()

