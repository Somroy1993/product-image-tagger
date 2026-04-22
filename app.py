import os
import streamlit as st

for _k, _v in st.secrets.items():
    os.environ.setdefault(_k, str(_v))

import pandas as pd
import threading
import time
from datetime import datetime
import re
import json
from src.db import insert_user_email, send_notification_email
from src.core import extract_product_attributes

# ============================================================================
# USAGE LIMITS
# ============================================================================
MAX_IMAGES_PER_SESSION = 10
MAX_IMAGE_SIZE_MB = 5
ALLOWED_EXTENSIONS = ["jpg", "jpeg", "png", "webp"]
SUPPORTED_DOMAINS = ["Fashion", "Electronics", "Furniture", "Food", "Generic"]

# ============================================================================
# PAGE CONFIG & STYLING
# ============================================================================
st.set_page_config(page_title="TagFlow AI", layout="wide", initial_sidebar_state="expanded")

# Custom CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
    
    * {
        font-family: 'Inter', sans-serif;
    }
    
    body {
        background-color: #ffffff;
    }
    
    .stSidebar {
        background-color: #16213e !important;
    }
    
    h1, h2, h3 {
        color: #1a1a2e;
    }
    
    .stButton > button {
        background-color: #e94560;
        color: white;
        border: none;
        border-radius: 6px;
    }
    
    .stButton > button:hover {
        background-color: #d63447;
    }
    
    .header-bar {
        background: linear-gradient(135deg, #0f3460 0%, #1a1a2e 100%);
        color: white;
        padding: 20px;
        border-radius: 10px;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# INITIALIZE SESSION STATE
# ============================================================================
if "email_verified" not in st.session_state:
    st.session_state.email_verified = False
if "extraction_results" not in st.session_state:
    st.session_state.extraction_results = None

# ============================================================================
# EMAIL GATE
# ============================================================================
def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

if not st.session_state.email_verified:
    st.markdown('<div class="header-bar"><h1>🏷️ TagFlow AI</h1><p>Automated Product Attribute Extraction</p></div>', unsafe_allow_html=True)
    
    with st.form("email_gate"):
        st.write("Enter your email to access this free demo tool.")
        email = st.text_input("Email Address", placeholder="your@email.com")
        submitted = st.form_submit_button("Get Started", use_container_width=True)
        
        if submitted:
            if not email:
                st.error("Please enter your email.")
            elif not validate_email(email):
                st.error("Please enter a valid email address.")
            else:
                try:
                    with st.spinner("🔐 Verifying your email..."):
                        insert_user_email(email, "TagFlow AI")
                        st.session_state.email_verified = True
                        st.session_state.user_email = email
                        threading.Thread(
                            target=send_notification_email,
                            args=(email, "TagFlow AI"),
                            daemon=True,
                        ).start()
                    st.success("✅ Welcome to TagFlow AI! Loading app…")
                    time.sleep(0.6)
                    st.rerun()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
else:
    # ============================================================================
    # MAIN APP UI
    # ============================================================================
    
    # Header
    st.markdown('<div class="header-bar"><h1>🏷️ TagFlow AI</h1><p>Automated Product Attribute Extraction</p></div>', unsafe_allow_html=True)
    
    # Sidebar
    with st.sidebar:
        st.markdown("### About TagFlow AI")
        st.write("""
        Upload product images and automatically extract attributes using AI vision.
        """)
        
        st.markdown("### Configuration")
        selected_domain = st.selectbox("Product Domain", SUPPORTED_DOMAINS)
        
        st.markdown("### Usage Limits")
        st.info(f"""
        • Max images: {MAX_IMAGES_PER_SESSION}
        • Max size: {MAX_IMAGE_SIZE_MB} MB each
        • Domains: {len(SUPPORTED_DOMAINS)}
        """)
        
        st.markdown("### Hire Me")
        st.markdown("[🔗 Upwork Profile](https://www.upwork.com/freelancers/~01c2ba71850d2192bb)")
        
        if st.button("🗑️ Clear Session"):
            st.session_state.clear()
            st.rerun()
    
    # Main content
    st.markdown("### Upload Product Images")
    st.write(f"Upload product images for attribute extraction ({selected_domain} domain)")
    
    uploaded_files = st.file_uploader(
        "Choose image(s)",
        type=ALLOWED_EXTENSIONS,
        accept_multiple_files=True,
        key="product_uploader"
    )
    
    # Extract button
    if st.button("🔍 Extract Attributes", use_container_width=True, type="primary"):
        if not uploaded_files:
            st.error("Please upload at least one image.")
        elif len(uploaded_files) > MAX_IMAGES_PER_SESSION:
            st.error(f"Maximum {MAX_IMAGES_PER_SESSION} images allowed per session.")
        else:
            with st.spinner("🔄 Extracting product attributes..."):
                try:
                    all_results = []
                    
                    # Display progress with columns
                    progress_bar = st.progress(0)
                    
                    for idx, file in enumerate(uploaded_files):
                        # Validate file size
                        file_size_mb = len(file.getvalue()) / (1024 * 1024)
                        if file_size_mb > MAX_IMAGE_SIZE_MB:
                            st.warning(f"⚠️ {file.name} exceeds {MAX_IMAGE_SIZE_MB} MB. Skipping.")
                            continue
                        
                        # Extract attributes
                        result = extract_product_attributes(
                            file.getvalue(),
                            file.name,
                            selected_domain
                        )
                        
                        if result:
                            all_results.append(result)
                        
                        # Update progress
                        progress_bar.progress((idx + 1) / len(uploaded_files))
                    
                    if all_results:
                        st.session_state.extraction_results = pd.DataFrame(all_results)
                        st.success(f"✅ Extracted attributes from {len(all_results)} image(s).")
                    else:
                        st.warning("No attributes extracted from images.")
                
                except Exception as e:
                    st.error(f"Error: {str(e)}")
    
    # Display results
    if st.session_state.extraction_results is not None:
        st.markdown("### Extraction Results")
        
        # Image gallery
        st.markdown("#### Product Gallery")
        cols = st.columns(3)
        for idx, file in enumerate(uploaded_files[:9]):  # Show first 9 images
            with cols[idx % 3]:
                st.image(file, use_container_width=True)
        
        # Results table
        st.markdown("#### Attributes Table")
        st.dataframe(st.session_state.extraction_results, use_container_width=True)
        
        # CSV Download
        csv_data = st.session_state.extraction_results.to_csv(index=False)
        st.download_button(
            label="📥 Download CSV",
            data=csv_data,
            file_name=f"product_attributes_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
        
        # Shopify format
        if st.button("📋 Copy for Shopify"):
            shopify_format = st.session_state.extraction_results.to_csv(index=False, sep="|")
            st.text_area("Shopify Format (pipe-delimited)", shopify_format, height=200)
    
    # Footer
    st.markdown("---")
    st.markdown("Built by Somnath Roy · [Upwork Profile](https://www.upwork.com/freelancers/~01c2ba71850d2192bb) · This is a free demo with usage limits.")
