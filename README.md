# Image Background Remover

A web-based tool that allows users to upload images and automatically remove their backgrounds using AI-powered image processing.

## Features

- Upload images in JPEG, PNG, or WebP format
- Automatic background removal using U2-Net AI model
- Side-by-side comparison of original and processed images
- Download processed images with transparent backgrounds in PNG format
- Support for processing multiple images in sequence
- User-friendly interface with clear error messages

## Requirements

- Python 3.8 or higher
- 10MB maximum file size for uploads
- Internet connection for initial model download

## Installation

1. Clone or download this repository

2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

Note: On first run, the application will automatically download the U2-Net model (~176MB). This is a one-time download.

## Usage

1. Start the Streamlit application:
```bash
streamlit run app.py
```

2. Open your web browser and navigate to the URL displayed in the terminal (typically `http://localhost:8501`)

3. Upload an image using the file uploader

4. Click the "Remove Background" button to process the image

5. View the original and processed images side-by-side

6. Download the processed image using the download button

7. Process additional images by uploading new files

## Project Structure

```
.
├── app.py                  # Main Streamlit frontend application
├── background_remover.py   # Backend image processing module
├── utils.py                # Utility functions
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)

## Limitations

- Maximum file size: 10MB
- Processing time varies with image size (typically 2-10 seconds)
- Requires significant memory for model loading (~176MB)

## Testing

Run the test suite:
```bash
pytest
```

Run property-based tests:
```bash
pytest -v
```

## Troubleshooting

**Model download fails:**
- Check your internet connection
- Ensure you have sufficient disk space (~200MB)

**Out of memory errors:**
- Try processing smaller images
- Close other applications to free up memory

**Upload fails:**
- Verify the file format is supported (JPEG, PNG, or WebP)
- Check that the file size is under 10MB

## License

This project uses the following open-source libraries:
- Streamlit (Apache 2.0)
- rembg (MIT)
- Pillow (HPND)
