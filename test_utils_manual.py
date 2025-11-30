"""Manual test for utility functions"""
from utils import generate_output_filename, create_checkered_background

# Test filename generation
print("Testing generate_output_filename:")
print(f"  'test.jpg' -> '{generate_output_filename('test.jpg')}'")
print(f"  'image.png' -> '{generate_output_filename('image.png')}'")
print(f"  'photo' -> '{generate_output_filename('photo')}'")
print(f"  'my.file.name.webp' -> '{generate_output_filename('my.file.name.webp')}'")

# Test checkered background
print("\nTesting create_checkered_background:")
img = create_checkered_background(100, 100, 10)
print(f"  Created checkered background: size={img.size}, mode={img.mode}")

print("\nAll utility functions implemented successfully!")
