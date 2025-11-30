# Backend processing module for image background removal

from dataclasses import dataclass
from typing import Optional, Tuple
from PIL import Image


@dataclass
class ImageData:
    """Container for image data and metadata"""
    original: Image.Image
    processed: Optional[Image.Image]
    filename: str
    file_size_mb: float
    format: str
    dimensions: Tuple[int, int]


@dataclass
class ProcessingResult:
    """Result of background removal operation"""
    success: bool
    processed_image: Optional[Image.Image]
    error_message: Optional[str]
    processing_time_seconds: float



def validate_image(file) -> Tuple[bool, str]:
    """
    Validate image file format and size.
    
    Args:
        file: Uploaded file object (Streamlit UploadedFile or file-like object)
        
    Returns:
        Tuple of (is_valid, error_message)
        - is_valid: True if validation passes, False otherwise
        - error_message: Empty string if valid, error description if invalid
    """
    try:
        # Check file size (10MB limit)
        file.seek(0, 2)  # Seek to end of file
        file_size_bytes = file.tell()
        file.seek(0)  # Reset to beginning
        
        # Handle empty files
        if file_size_bytes == 0:
            return False, "The uploaded file is empty. Please select a valid image file."
        
        file_size_mb = file_size_bytes / (1024 * 1024)
        
        if file_size_mb > 10:
            return False, f"File size ({file_size_mb:.2f}MB) exceeds the 10MB limit. Please upload a smaller image or compress it before uploading."
        
        # Try to open and validate image format
        try:
            img = Image.open(file)
            file.seek(0)  # Reset file pointer for later use
            
            # Check if format is supported (JPEG, PNG, WebP)
            supported_formats = ['JPEG', 'PNG', 'WEBP']
            
            if img.format not in supported_formats:
                return False, f"Unsupported file format: {img.format}. Please upload a JPEG, PNG, or WebP image."
            
            # Verify image can be loaded (not corrupted)
            img.verify()
            file.seek(0)  # Reset after verify
            
            return True, ""
            
        except (IOError, OSError):
            file.seek(0)  # Reset file pointer
            return False, "The image file appears to be corrupted or invalid. Please try a different image."
        except Exception as e:
            file.seek(0)  # Reset file pointer
            return False, "Unable to process this image file. Please ensure it's a valid JPEG, PNG, or WebP image."
    
    except Exception as e:
        # Catch any unexpected errors during validation
        try:
            file.seek(0)  # Try to reset file pointer
        except:
            pass
        return False, "An error occurred while validating the file. Please try uploading again."



import time
from rembg import remove
import logging

# Configure logging for error tracking
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


def remove_background(input_image: Image.Image) -> ProcessingResult:
    """
    Remove background from image using rembg library with U2-Net model.
    
    Args:
        input_image: PIL Image object to process
        
    Returns:
        ProcessingResult containing success status, processed image, error message, and processing time
    """
    start_time = time.time()
    
    try:
        # Validate input image
        if input_image is None:
            return ProcessingResult(
                success=False,
                processed_image=None,
                error_message="No image provided for processing. Please upload an image first.",
                processing_time_seconds=0.0
            )
        
        # Check image dimensions to prevent excessive memory usage
        width, height = input_image.size
        max_pixels = 25_000_000  # ~5000x5000 pixels
        
        if width * height > max_pixels:
            return ProcessingResult(
                success=False,
                processed_image=None,
                error_message=f"Image is too large ({width}x{height} pixels). Please use an image smaller than 5000x5000 pixels.",
                processing_time_seconds=time.time() - start_time
            )
        
        # Process image with rembg (U2-Net model is loaded automatically on first use)
        try:
            output_image = remove(input_image)
        except ImportError as e:
            logger.error(f"Model loading error: {e}")
            return ProcessingResult(
                success=False,
                processed_image=None,
                error_message="Background removal model could not be loaded. Please ensure all dependencies are installed correctly.",
                processing_time_seconds=time.time() - start_time
            )
        
        # Verify output image was created successfully
        if output_image is None:
            return ProcessingResult(
                success=False,
                processed_image=None,
                error_message="Background removal failed to produce an output. Please try a different image.",
                processing_time_seconds=time.time() - start_time
            )
        
        processing_time = time.time() - start_time
        
        return ProcessingResult(
            success=True,
            processed_image=output_image,
            error_message=None,
            processing_time_seconds=processing_time
        )
        
    except MemoryError as e:
        logger.error(f"Memory error during processing: {e}")
        processing_time = time.time() - start_time
        return ProcessingResult(
            success=False,
            processed_image=None,
            error_message="Not enough memory to process this image. Please try with a smaller image or close other applications.",
            processing_time_seconds=processing_time
        )
    
    except OSError as e:
        logger.error(f"OS error during processing: {e}")
        processing_time = time.time() - start_time
        return ProcessingResult(
            success=False,
            processed_image=None,
            error_message="A system error occurred during processing. Please try again.",
            processing_time_seconds=processing_time
        )
        
    except Exception as e:
        logger.error(f"Unexpected error during background removal: {e}")
        processing_time = time.time() - start_time
        return ProcessingResult(
            success=False,
            processed_image=None,
            error_message="An unexpected error occurred during background removal. Please try again with a different image.",
            processing_time_seconds=processing_time
        )



import io


def convert_to_png(image: Image.Image) -> bytes:
    """
    Convert image to PNG format with transparency preserved.
    
    Args:
        image: PIL Image object to convert
        
    Returns:
        PNG image data as bytes
        
    Raises:
        ValueError: If image is None or invalid
        Exception: If conversion fails
    """
    try:
        # Validate input
        if image is None:
            raise ValueError("No image provided for conversion")
        
        # Ensure image is in RGBA mode to preserve transparency
        if image.mode != 'RGBA':
            image = image.convert('RGBA')
        
        # Create bytes buffer
        buffer = io.BytesIO()
        
        # Save as PNG with no compression (compress_level=0) to preserve quality
        # PNG is lossless, so we don't need to worry about quality degradation
        image.save(buffer, format='PNG', compress_level=0)
        
        # Get bytes and reset buffer
        buffer.seek(0)
        png_bytes = buffer.getvalue()
        
        # Verify we got valid data
        if len(png_bytes) == 0:
            raise ValueError("PNG conversion produced empty output")
        
        return png_bytes
        
    except ValueError as e:
        logger.error(f"Validation error in convert_to_png: {e}")
        raise
    except Exception as e:
        logger.error(f"Error converting image to PNG: {e}")
        raise Exception("Failed to convert image to PNG format")
