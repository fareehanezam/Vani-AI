import streamlit as st
import pymongo

def connect_to_db():
    """Establishes a connection to the MongoDB database."""
    try:
        uri = st.secrets["MONGO_URI"]
        client = pymongo.MongoClient(uri)
        client.admin.command('ping')
        print("Pinged your deployment. You successfully connected to MongoDB!")
        db = client['Vani-AI-DB']
        users_collection = db['users']
        return users_collection
    except Exception as e:
        print(f"Failed to connect to MongoDB: {e}")
        return None

users_collection = connect_to_db()

def get_user(username):
    """Retrieves a specific user's profile from MongoDB."""
    if users_collection is None:
        return None
    return users_collection.find_one({"username": username})

def create_user(username, password, role, full_name, bio):
    """Adds a new user to the MongoDB collection."""
    if users_collection is None:
        return "CONNECTION_ERROR"
        
    if users_collection.find_one({"username": username}):
        return "EXISTS"
        
    user_document = {
        "username": username,
        "password": password,
        "role": role,
        "full_name": full_name,
        "bio": bio
    }
    users_collection.insert_one(user_document)
    return "SUCCESS"

def authenticate_user(username, password):
    """Checks if a username and password are valid against MongoDB."""
    if users_collection is None:
        return "CONNECTION_ERROR"
        
    user = get_user(username)
    if user and user['password'] == password:
        st.session_state['logged_in'] = True
        st.session_state['username'] = username
        st.session_state['role'] = user['role']
        return "SUCCESS"
    return "INVALID_CREDENTIALS"
