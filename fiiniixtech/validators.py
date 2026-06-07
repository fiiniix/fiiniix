"""
Custom file upload validators for the fiiniix project.
Protects against:
- Oversized uploads (DoS attacks)
- Malicious file content (polyglot images)
- Dangerous filename patterns (path traversal)
- Non-image files uploaded to ImageField
"""
import os
from django.core.exceptions import ValidationError
from django.template.defaultfilters import filesizeformat


# Max upload size: 5 MB
MAX_IMAGE_SIZE = 5 * 1024 * 1024

# Allowed image MIME types
ALLOWED_IMAGE_TYPES = {
    'jpeg', 'jpg', 'png', 'gif', 'bmp', 'webp',
}

# Dangerous filename patterns to block
DANGEROUS_FILENAME_PATTERNS = [
    '..',       # Path traversal
    '/',        # Absolute path
    '\\',       # Windows path traversal
    '%00',      # Null byte injection
    '<script',  # XSS in filename
    '<?',       # PHP code injection
]


def validate_image_size(file):
    """Reject images larger than MAX_IMAGE_SIZE."""
    if file.size > MAX_IMAGE_SIZE:
        raise ValidationError(
            f'Image file is too large ({filesizeformat(file.size)}). '
            f'Maximum allowed size is {filesizeformat(MAX_IMAGE_SIZE)}.'
        )


def validate_image_extension(file):
    """Reject non-image file extensions."""
    ext = os.path.splitext(file.name)[1].lower().lstrip('.')
    if ext not in ALLOWED_IMAGE_TYPES:
        raise ValidationError(
            f'File type "{ext}" is not allowed. '
            f'Allowed types: {", ".join(sorted(ALLOWED_IMAGE_TYPES))}'
        )


def validate_image_content(file):
    """
    Verify the file is actually an image by checking its magic bytes,
    not just its extension. This prevents polyglot attacks (e.g., PHP code
    disguised as a JPEG).
    """
    # Read the first 32 bytes to check file signature
    magic_bytes = file.read(32)
    file.seek(0)  # Reset file pointer

    # Check for GIF magic bytes (GIF87a or GIF89a)
    if magic_bytes.startswith(b'GIF87a') or magic_bytes.startswith(b'GIF89a'):
        return
    # Check for JPEG magic bytes (SOI marker: FF D8)
    if magic_bytes.startswith(b'\xff\xd8'):
        return
    # Check for PNG magic bytes
    if magic_bytes.startswith(b'\x89PNG\r\n\x1a\n'):
        return
    # Check for BMP magic bytes (BM)
    if magic_bytes.startswith(b'BM'):
        return
    # Check for WebP magic bytes (RIFF + WEBP)
    if magic_bytes.startswith(b'RIFF') and b'WEBP' in magic_bytes[:12]:
        return

    raise ValidationError(
        'The file does not appear to be a valid image. '
        'Please upload a real image file.'
    )


def validate_filename_safe(file):
    """
    Block filenames containing path traversal patterns, null bytes,
    or script injection attempts.
    """
    name = file.name
    for pattern in DANGEROUS_FILENAME_PATTERNS:
        if pattern in name:
            raise ValidationError(
                f'Filename contains unsafe characters or patterns: "{pattern}". '
                'Please rename the file and try again.'
            )


def validate_image_file(file):
    """
    Combined validator for image uploads - runs all checks.
    Use this as a single validator in ImageField definitions.
    """
    validate_filename_safe(file)
    validate_image_extension(file)
    validate_image_size(file)
    validate_image_content(file)