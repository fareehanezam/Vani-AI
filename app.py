import streamlit as st
from ui_components import (
    display_header, get_user_inputs, display_results, display_gallery, 
    display_login_form, display_registration_form, display_profile_page
)
from ai_agent import generate_artisan_content
import config
import database as db
from io import BytesIO

def main_app():
    """The main application view shown after a user logs in."""
    st.sidebar.title(f"Welcome, {st.session_state['username']}!")
    st.sidebar.markdown(f"**Role:** {st.session_state['role']}")
    
    pages = ["Artisan Gallery", "My Profile"]
    if st.session_state['role'] == "Seller (Artisan)":
        pages.insert(0, "Content Generator")
    
    page = st.sidebar.radio("Navigation", pages)
    st.sidebar.markdown("---")

    if page == "Content Generator":
        page_generator()
    elif page == "Artisan Gallery":
        display_gallery()
    elif page == "My Profile":
        display_profile_page()

def page_generator():
    """The page for artisans to generate content."""
    user_data = db.get_user(st.session_state['username'])
    artisan_name = user_data.get('full_name', st.session_state['username'])
    
    # In a real app, contact details would come from the user's profile
    contact_details = {"email": "user@example.com", "instagram": "@user"} 

    uploaded_image, material, currency, price, shipping_info, language, tone, generate_button = get_user_inputs()
    
    if 'temp_content' not in st.session_state:
        st.session_state.temp_content = None

    if generate_button:
        if not all([uploaded_image, material, price]):
            st.warning("Please upload an image and fill in material and price.")
        else:
            with st.spinner("Vani-AI is crafting your content..."):
                image_bytes = BytesIO(uploaded_image.getvalue())
                generated_text = generate_artisan_content(
                    image_bytes=image_bytes, material=material, currency=currency, 
                    price=price, contact_details=contact_details, 
                    shipping_info=shipping_info, language=language, tone=tone, 
                    artisan_name=artisan_name
                )
                st.session_state.temp_content = {
                    "generated_text": generated_text, "image": image_bytes,
                    "artisan_username": st.session_state['username'], "currency": currency,
                    "price": price, "shipping_info": shipping_info
                }

    if st.session_state.temp_content:
        parsed_content = display_results(st.session_state.temp_content["generated_text"])
        if parsed_content:
            st.markdown("---")
            if st.button("Add to Public Gallery ✅", type="primary"):
                new_post = st.session_state.temp_content.copy()
                new_post["content"] = parsed_content
                del new_post["generated_text"]
                
                if 'posts' not in st.session_state:
                    st.session_state.posts = []
                st.session_state.posts.append(new_post)
                st.session_state.temp_content = None
                st.rerun()

def login_register_page():
    """The view for users who are not logged in."""
    st.info("Welcome to Vani-AI! Please log in or create an account.")
    login_tab, register_tab = st.tabs(["Login", "Register"])
    with login_tab:
        display_login_form()
    with register_tab:
        display_registration_form()

def main():
    st.set_page_config(page_title="Vani-AI", page_icon="🎨", layout="wide")
    
    # db.init_db() <-- THIS LINE WAS REMOVED AS IT IS NO LONGER NEEDED

    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False

    display_header()
    
    if st.session_state['logged_in']:
        main_app()
    else:
        login_register_page()

if __name__ == "__main__":
    main()
