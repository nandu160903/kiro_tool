"""
Main Streamlit application for Image Background Remover.
Provides a web interface for uploading images and removing backgrounds.
"""

import streamlit as st
from PIL import Image
from background_remover import validate_image, remove_background, convert_to_png
from utils import generate_output_filename, create_checkered_background


def render_upload_section():
    """
    Render file upload widget and handle file upload with validation.
    
    Returns:
        Uploaded file object if valid, None otherwise
    """
    st.subheader("📤 Upload Image")
    st.markdown("**Supported formats:** JPEG, PNG, WebP | **Maximum size:** 10MB")
    
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=["jpg", "jpeg", "png", "webp"],
        help="Upload a JPEG, PNG, or WebP image (max 10MB)"
    )
    
    if uploaded_file is not None:
        # Show loading indicator during validation
        with st.spinner("Validating image..."):
            # Validate the uploaded file
            is_valid, error_message = validate_image(uploaded_file)
        
        if not is_valid:
            # Display informative error message with actionable suggestions
            st.error(f"❌ {error_message}")
            return None
        else:
            # Display success message for valid upload
            st.success("✅ Image uploaded successfully!")
            return uploaded_file
    
    return None


def render_preview_section(original_image, processed_image=None, is_processing=False):
    """
    Display original and processed images with preview functionality.
    
    Args:
        original_image: PIL Image object of the original image
        processed_image: PIL Image object of the processed image (optional)
        is_processing: Boolean indicating if processing is in progress
    """
    st.markdown("---")
    st.subheader("🖼️ Image Preview")
    
    if is_processing:
        # Display loading indicator during processing
        with st.spinner("Processing image... This may take a few seconds."):
            st.empty()
        return
    
    if processed_image is None:
        # Show only original image after upload
        st.markdown("**Original Image**")
        
        # Scale image proportionally to fit viewport
        display_image = scale_image_for_display(original_image, max_width=800)
        st.image(display_image, use_container_width=False)
        
    else:
        # Show both original and processed images side-by-side
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Original Image**")
            display_original = scale_image_for_display(original_image, max_width=600)
            st.image(display_original, use_container_width=True)
        
        with col2:
            st.markdown("**Processed Image (Background Removed)**")
            
            # Apply checkered background to processed image with transparency
            display_processed = apply_checkered_background(processed_image)
            display_processed = scale_image_for_display(display_processed, max_width=600)
            st.image(display_processed, use_container_width=True)


def scale_image_for_display(image, max_width=800, max_height=600):
    """
    Scale image proportionally to fit viewport while maintaining aspect ratio.
    
    Args:
        image: PIL Image object
        max_width: Maximum width in pixels
        max_height: Maximum height in pixels
        
    Returns:
        Scaled PIL Image object
    """
    width, height = image.size
    
    # Calculate scaling factor to fit within max dimensions
    width_ratio = max_width / width
    height_ratio = max_height / height
    scale_factor = min(width_ratio, height_ratio, 1.0)  # Don't upscale
    
    if scale_factor < 1.0:
        new_width = int(width * scale_factor)
        new_height = int(height * scale_factor)
        return image.resize((new_width, new_height), Image.LANCZOS)
    
    return image


def apply_checkered_background(image):
    """
    Apply checkered background pattern to image with transparency.
    
    Args:
        image: PIL Image object with alpha channel
        
    Returns:
        PIL Image object with checkered background applied
    """
    # Ensure image has alpha channel
    if image.mode != 'RGBA':
        image = image.convert('RGBA')
    
    # Create checkered background matching image dimensions
    width, height = image.size
    checkered = create_checkered_background(width, height, square_size=20)
    
    # Convert checkered to RGBA
    checkered = checkered.convert('RGBA')
    
    # Composite the image over the checkered background
    result = Image.alpha_composite(checkered, image)
    
    return result


def create_download_button(image, original_filename):
    """
    Generate download button for processed image.
    
    Args:
        image: PIL Image object to download
        original_filename: Original filename to base the output name on
    """
    try:
        # Convert processed image to PNG bytes
        png_bytes = convert_to_png(image)
        
        # Use generated filename with background removal suffix
        output_filename = generate_output_filename(original_filename)
        
        # Provide download button
        st.download_button(
            label="⬇️ Download Processed Image",
            data=png_bytes,
            file_name=output_filename,
            mime="image/png",
            type="primary",
            use_container_width=True
        )
    except Exception as e:
        st.error("Unable to prepare the image for download. Please try processing the image again.")


def main():
    """Main application entry point"""
    # Set up Streamlit page configuration
    st.set_page_config(
        page_title="Image Background Remover",
        page_icon="🖼️",
        layout="wide",
        initial_sidebar_state="collapsed"
    )
    
    # Initialize session state for managing application state
    if 'processed_image' not in st.session_state:
        st.session_state.processed_image = None
    if 'original_image' not in st.session_state:
        st.session_state.original_image = None
    if 'original_filename' not in st.session_state:
        st.session_state.original_filename = None
    if 'processing_complete' not in st.session_state:
        st.session_state.processing_complete = False
    
    # Display title and description
    st.title("🖼️ Image Background Remover")
    st.markdown("Upload an image and remove its background with AI-powered processing.")
    st.markdown("---")
    
    # Render upload section
    uploaded_file = render_upload_section()
    
    # Handle file upload
    if uploaded_file is not None:
        try:
            # Clear previous results when new image is uploaded
            if st.session_state.original_filename != uploaded_file.name:
                st.session_state.processed_image = None
                st.session_state.processing_complete = False
            
            # Load the image
            try:
                original_image = Image.open(uploaded_file)
            except Exception as e:
                st.error("Unable to open the uploaded image. Please ensure the file is a valid image.")
                return
            
            # Store in session state
            st.session_state.original_image = original_image
            st.session_state.original_filename = uploaded_file.name
            
            # Display original image preview
            if not st.session_state.processing_complete:
                render_preview_section(original_image)
            
            # Add "Remove Background" button
            if not st.session_state.processing_complete:
                st.markdown("---")
                if st.button("🎨 Remove Background", type="primary", use_container_width=True):
                    # Show loading spinner during processing
                    with st.spinner("🔄 Removing background... This may take a few seconds."):
                        try:
                            # Call backend remove_background() function
                            result = remove_background(original_image)
                            
                            # Handle processing errors
                            if not result.success:
                                st.error(f"❌ {result.error_message}")
                            else:
                                # Store processed image in session state
                                st.session_state.processed_image = result.processed_image
                                st.session_state.processing_complete = True
                                
                                # Display success message
                                st.success(f"✅ Background removed successfully in {result.processing_time_seconds:.2f} seconds!")
                                
                                # Rerun to update display
                                st.rerun()
                        except Exception as e:
                            st.error("An unexpected error occurred during processing. Please try again or use a different image.")
        except Exception as e:
            st.error("An error occurred while handling the uploaded file. Please try uploading again.")
        
        # Display both images after processing
        if st.session_state.processing_complete and st.session_state.processed_image is not None:
            render_preview_section(
                st.session_state.original_image,
                st.session_state.processed_image
            )
            
            # Provide download button after successful processing
            st.markdown("---")
            st.info("💡 Your processed image is ready! Click the button below to download it.")
            create_download_button(
                st.session_state.processed_image,
                st.session_state.original_filename
            )
            
            # Add "Process Another Image" option after completion
            st.markdown("---")
            if st.button("🔄 Process Another Image", use_container_width=True):
                # Reset interface to initial state on new upload
                st.session_state.processed_image = None
                st.session_state.original_image = None
                st.session_state.original_filename = None
                st.session_state.processing_complete = False
                st.success("✅ Ready for a new image!")
                st.rerun()
    
    # Display instructions when no image is uploaded
    elif st.session_state.original_image is None:
        st.info("👆 Upload an image to get started! Supported formats: JPEG, PNG, WebP (max 10MB)")


if __name__ == "__main__":
    main()
