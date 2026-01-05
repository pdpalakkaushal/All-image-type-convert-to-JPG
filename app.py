import streamlit as st
import zipfile
import os
import shutil
from PIL import Image, UnidentifiedImageError
import re
from io import BytesIO

# ---------- Helpers ----------
def sanitize_filename(filename):
    return re.sub(r'[\\/*?:"<>|=,&]', '_', filename)

# ---------- Streamlit UI ----------
st.set_page_config(page_title="ZIP to JPG Converter", page_icon="🖼️")
st.title("🖼️ ZIP Image → JPG Converter")
st.write("Upload a ZIP file containing images. All images will be converted to JPG and returned as a ZIP.")

uploaded_zip = st.file_uploader("Upload ZIP file", type=["zip"])

if uploaded_zip:
    if st.button("Convert to JPG"):
        with st.spinner("Processing images..."):
            temp_dir = "temp_images"
            jpg_dir = "jpg_images"

            # Clean old runs
            for folder in [temp_dir, jpg_dir]:
                if os.path.exists(folder):
                    shutil.rmtree(folder)
            os.makedirs(temp_dir, exist_ok=True)
            os.makedirs(jpg_dir, exist_ok=True)

            # Save uploaded ZIP
            zip_path = os.path.join(temp_dir, "input.zip")
            with open(zip_path, "wb") as f:
                f.write(uploaded_zip.read())

            # Extract ZIP
            try:
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_dir)
            except zipfile.BadZipFile:
                st.error("Invalid ZIP file")
                st.stop()

            converted_count = 0
            for root_dir, _, files in os.walk(temp_dir):
                for file in files:
                    file_path = os.path.join(root_dir, file)
                    if file.endswith('.zip'):
                        continue
                    try:
                        img = Image.open(file_path).convert('RGB')
                        safe_name = sanitize_filename(os.path.splitext(file)[0])
                        new_filename = safe_name + '.jpg'
                        img.save(os.path.join(jpg_dir, new_filename), 'JPEG')
                        converted_count += 1
                    except UnidentifiedImageError:
                        pass
                    except Exception:
                        pass

            if converted_count == 0:
                st.warning("No valid images found.")
                shutil.rmtree(temp_dir)
                shutil.rmtree(jpg_dir)
                st.stop()

            # Create output ZIP in memory
            output_zip = BytesIO()
            with zipfile.ZipFile(output_zip, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file in os.listdir(jpg_dir):
                    zipf.write(os.path.join(jpg_dir, file), arcname=file)

            output_zip.seek(0)

            st.success(f"✅ {converted_count} images converted!")
            st.download_button(
                label="⬇️ Download JPG ZIP",
                data=output_zip,
                file_name="converted_images.zip",
                mime="application/zip"
            )

            shutil.rmtree(temp_dir)
            shutil.rmtree(jpg_dir)
