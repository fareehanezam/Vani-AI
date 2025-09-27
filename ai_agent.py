import google.generativeai as genai
from PIL import Image
import config
from io import BytesIO

def configure_ai():
    """Initializes the AI model with the API key."""
    try:
        genai.configure(api_key=config.API_KEY)
    except Exception as e:
        print(f"Error configuring AI: {e}")
        raise

def generate_artisan_content(image_bytes, material, currency, price, contact_details, shipping_info, language, tone, artisan_name):
    """Generates marketing content based on structured user inputs."""
    try:
        configure_ai()
        # THIS IS THE CHANGE: Switched from 'gemini-1.5-pro-latest' to the faster 'gemini-1.5-flash-latest'
        model = genai.GenerativeModel('gemini-1.5-flash-latest')
        img = Image.open(image_bytes)

        # --- Format contact and shipping info into readable strings ---
        contact_lines = []
        if contact_details.get('email'):
            contact_lines.append(f"Email: {contact_details['email']}")
        if contact_details.get('instagram'):
            contact_lines.append(f"Instagram: {contact_details['instagram']}")
        if contact_details.get('whatsapp'):
            contact_lines.append(f"WhatsApp: {contact_details['whatsapp']}")
        contact_string = "\\n".join(contact_lines) if contact_lines else "Contact information not provided."

        if shipping_info['option'] == 'Ships Globally':
            shipping_string = "Ships Globally"
        elif shipping_info['regions']:
            shipping_string = f"Ships to the following regions: {', '.join(shipping_info['regions'])}"
        else:
            shipping_string = "Shipping information not specified."
        # --- End Formatting ---

        prompt = f"""
        You are a marketing expert helping a local artisan sell their craft online.
        Your task is to generate compelling marketing content based on the provided image and highly structured details.
        The output must be in the {language} language.

        **Artisan's Input:**
        - **Artisan's Name:** {artisan_name}
        - **Material:** {material}
        - **Price:** {price} {currency}
        - **Shipping Availability:** {shipping_string}
        - **Contact to Purchase:**\\n{contact_string}
        - **Marketing Tone:** {tone}

        **Your Task (Generate the following in {language}):**

        1.  **Product Titles (3 options):** Create three unique and attractive titles.
        2.  **Product Description (1 detailed paragraph):** Write an engaging description. Highlight craftsmanship, material, and cultural value. Use the '{tone}' tone. Mention it is handmade by {artisan_name}. **Crucially, end the description by telling customers how to purchase using the provided contact details.**
        3.  **Social Media Caption (1 short paragraph):** Write a shareable caption for Instagram. Include a clear call-to-action to purchase using the contact details.
        4.  **Hashtags (list of 10):** Provide 10 relevant hashtags.

        **Output Format (Strictly follow this structure):**
        **TITLES:**
        - [Title 1]
        - [Title 2]
        - [Title 3]
        **DESCRIPTION:**
        [Your detailed paragraph here]
        **SOCIAL MEDIA CAPTION:**
        [Your caption here]
        **HASHTAGS:**
        #hashtag1 #hashtag2 #hashtag3 ...
        """
        
        response = model.generate_content([prompt, img])
        return response.text

    except Exception as e:
        print(f"An error occurred while generating content: {e}")
        return f"Error: Could not generate content. Please check your API key and network connection. Details: {e}"
