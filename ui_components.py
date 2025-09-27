import streamlit as st
import re
from utils import SUPPORTED_LANGUAGES, MARKETING_TONES, CURRENCIES, SHIPPING_REGIONS
import database as db

# --- Login & Registration UI ---

def display_login_form():
    """Shows the login form and handles authentication."""
    st.subheader("Login to Your Account")
    with st.form("login_form"):
        username = st.text_input("Username").lower()
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")
        if submitted:
            result = db.authenticate_user(username, password)
            if result == "SUCCESS":
                st.success("Logged in successfully!")
                st.rerun()
            elif result == "CONNECTION_ERROR":
                st.error("Failed to connect to the database. Please contact support.")
            else: # INVALID_CREDENTIALS
                st.error("Invalid username or password.")

def display_registration_form():
    """Shows the user registration form."""
    st.subheader("Create a New Account")
    with st.form("registration_form"):
        full_name = st.text_input("Full Name")
        username = st.text_input("Choose a Username").lower()
        password = st.text_input("Choose a Password", type="password")
        role = st.selectbox("I am a...", ["Seller (Artisan)", "Buyer", "Delivery Partner"])
        bio = st.text_area("Your Bio (Tell us about yourself or your services)")
        submitted = st.form_submit_button("Register")
        if submitted:
            if not all([full_name, username, password, role, bio]):
                st.warning("Please fill out all fields.")
            else:
                result = db.create_user(username, password, role, full_name, bio)
                if result == "SUCCESS":
                    st.success("Account created! You can now log in.")
                elif result == "EXISTS":
                    st.error("Username already exists. Please choose another.")
                elif result == "CONNECTION_ERROR":
                    st.error("Failed to connect to the database. The app administrator should check the connection settings.")

# --- The rest of the file is unchanged, but included for completeness ---

def display_profile_page():
    """Displays the profile of the currently logged-in user."""
    st.header(f"My Profile")
    username = st.session_state['username']
    user_data = db.get_user(username)

    if user_data:
        st.subheader(user_data['full_name'])
        st.info(f"**Role:** {user_data['role']}")
        st.markdown("**Bio:**")
        st.write(user_data['bio'])
        
    if st.button("Logout"):
        for key in list(st.session_state.keys()):
            del st.session_state[key]
        st.rerun()

def display_header():
    st.title("Vani-AI: The Artisan's Digital Voice 🎨")

def get_user_inputs():
    st.header("Create Your Product Post")
    st.info("Fill in the details below to generate marketing content for your product.")
    
    uploaded_image = st.file_uploader("1. Upload a Photo of Your Handicraft", type=["jpg", "jpeg", "png"])
    material = st.text_input("2. What is the primary material? (e.g., Clay, Cotton, Wood)")
    
    st.subheader("💰 Pricing")
    col1, col2 = st.columns(2)
    with col1:
        currency = st.selectbox("Currency", options=CURRENCIES.keys())
    with col2:
        price = st.text_input("Price (e.g., 15.00)")

    st.subheader("🚚 Shipping Options")
    shipping_option = st.radio("Where do you ship to?", ("Ships Globally", "Ships to Specific Regions"), horizontal=True)
    shipping_regions = []
    if shipping_option == "Ships to Specific Regions":
        shipping_regions = st.multiselect("Select regions you ship to:", options=SHIPPING_REGIONS.keys())
    
    st.subheader("✍️ Content Style")
    language = st.selectbox("Output Language", options=list(SUPPORTED_LANGUAGES.values()), index=0)
    tone = st.selectbox("Marketing Tone", options=MARKETING_TONES)
    
    generate_button = st.button("Generate Content ✨", type="primary")

    shipping_info = {"option": shipping_option, "regions": shipping_regions}
    return uploaded_image, material, currency, price, shipping_info, language, tone, generate_button

def display_results(content_text):
    st.markdown("---")
    st.header("Tada! Here is your generated content:")
    parsed_content = parse_generated_content(content_text)
    if "error" in parsed_content:
        st.error("Could not parse the AI's response.")
        with st.expander("Click to see the raw AI output for debugging"):
            st.text(parsed_content["error"])
        return None
    st.balloons()
    tab1, tab2, tab3, tab4 = st.tabs(["Titles", "Description", "Social Media Post", "Hashtags"])
    with tab1:
        st.subheader("🛒 Product Titles")
        st.markdown(parsed_content.get('titles', 'Not generated.'))
    with tab2:
        st.subheader("📝 Product Description")
        st.markdown(parsed_content.get('description', 'Not generated.'))
    with tab3:
        st.subheader("📱 Social Media Caption")
        st.markdown(parsed_content.get('social_media_caption', 'Not generated.'))
    with tab4:
        st.subheader("＃ Hashtags")
        st.markdown(parsed_content.get('hashtags', 'Not generated.'))
    return parsed_content

def parse_generated_content(text):
    content = {}
    titles_match = re.search(r'\\*\\*TITLES:\\*\\*(.*?)\\*\\*DESCRIPTION:\\*\\*', text, re.IGNORECASE | re.DOTALL)
    if titles_match:
        content['titles'] = titles_match.group(1).strip()
    desc_match = re.search(r'\\*\\*DESCRIPTION:\\*\\*(.*?)\\*\\*SOCIAL MEDIA CAPTION:\\*\\*', text, re.IGNORECASE | re.DOTALL)
    if desc_match:
        content['description'] = desc_match.group(1).strip()
    caption_match = re.search(r'\\*\\*SOCIAL MEDIA CAPTION:\\*\\*(.*?)\\*\\*HASHTAGS:\\*\\*', text, re.IGNORECASE | re.DOTALL)
    if caption_match:
        content['social_media_caption'] = caption_match.group(1).strip()
    hashtags_match = re.search(r'\\*\\*HASHTAGS:\\*\\*(.*)', text, re.IGNORECASE | re.DOTALL)
    if hashtags_match:
        content['hashtags'] = hashtags_match.group(1).strip()
    if not content:
        return {"error": text}
    return content

def display_gallery():
    st.header("🎨 Artisan Gallery")
    st.info("Browse products from our talented artisans!")
    st.markdown("---")
    if 'posts' not in st.session_state or not st.session_state.posts:
        st.warning("The gallery is empty! Be the first to generate content and add your product.")
        return
    for post in reversed(st.session_state.posts):
        with st.container(border=True):
            user_data = db.get_user(post['artisan_username'])
            col1, col2 = st.columns([1, 2])
            with col1:
                st.image(post['image'], use_column_width=True)
            with col2:
                st.markdown(f"**By:** {user_data.get('full_name', post['artisan_username'])}")
                with st.expander("Read full description and contact details"):
                    st.markdown(post['content'].get('description', 'No description available.'))
