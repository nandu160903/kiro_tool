# Utility functions for image processing

from PIL import Image
import numpy as np


def get_file_size_mb(file) -> float:
    """
    Calculate file size in megabytes.
    
    Args:
        file: File-like object (Streamlit UploadedFile or similar)
        
    Returns:
        File size in megabytes as a float
    """
    # Save current position
    current_position = file.tell()
    
    # Seek to end to get size
    file.seek(0, 2)
    file_size_bytes = file.tell()
    
    # Restore original position
    file.seek(current_position)
    
    # Convert bytes to megabytes
    file_size_mb = file_size_bytes / (1024 * 1024)
    
    return file_size_mb


def generate_output_filename(original_name: str) -> str:
    """
    Generate filename for processed image with background removal suffix.
    
    Args:
        original_name: Original filename (with or without extension)
        
    Returns:
        New filename with background removal suffix and .png extension
    """
    # Remove extension from original name
    if '.' in original_name:
        name_without_ext = original_name.rsplit('.', 1)[0]
    else:
        name_without_ext = original_name
    
    # Add suffix and .png extension
    output_filename = f"{name_without_ext}_no_bg.png"
    
    return output_filename


def create_checkered_background(width: int = 800, height: int = 600, square_size: int = 20) -> Image.Image:
    """
    Create a checkered background pattern for transparency visualization.
    
    Args:
        width: Width of the checkered background in pixels
        height: Height of the checkered background in pixels
        square_size: Size of each checkered square in pixels
        
    Returns:
        PIL Image with checkered pattern (light and dark gray squares)
    """
    # Create array for the image
    img_array = np.zeros((height, width, 3), dtype=np.uint8)
    
    # Define colors for checkered pattern (light gray and dark gray)
    color1 = 200  # Light gray
    color2 = 150  # Dark gray
    
    # Fill the array with checkered pattern
    for y in range(height):
        for x in range(width):
            # Determine which square we're in
            square_x = x // square_size
            square_y = y // square_size
            
            # Alternate colors based on position
            if (square_x + square_y) % 2 == 0:
                img_array[y, x] = [color1, color1, color1]
            else:
                img_array[y, x] = [color2, color2, color2]
    
    # Convert numpy array to PIL Image
    checkered_img = Image.fromarray(img_array, mode='RGB')
    
    return checkered_img
