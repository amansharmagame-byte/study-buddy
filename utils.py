import os
from openai import OpenAI
from dotenv import load_dotenv
from prompts import SYSTEM_PROMPT

# Load environment variables from .env file
load_dotenv()

def get_gemini_client():
    """
    Retrieves the GEMINI_API_KEY from environment variables and
    returns a configured OpenAI client pointed at Gemini's compatible endpoint.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key.strip() == "" or api_key == "your_gemini_api_key_here":
        raise ValueError(
            "API key not found. Please create a `.env` file in the "
            "project directory and set the `GEMINI_API_KEY` variable with your actual key."
        )
    
    # Initialize OpenAI client with the Gemini API endpoint
    client = OpenAI(
        api_key=api_key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
    return client

def get_ai_response(messages, mode=None):
    """
    Sends the chat history to the Gemini API.
    Inserts the core system prompt at the beginning of the messages list.
    Handles exceptions and returns friendly error messages on failure.
    """
    try:
        # Get the client
        client = get_gemini_client()
        
        # Prepare the list of messages with system prompt in front
        # We make a copy of messages to avoid mutating the user's chat history state
        api_messages = [{"role": "system", "content": SYSTEM_PROMPT}] + messages
        
        # Make the API call
        response = client.chat.completions.create(
            model="gemini-2.5-flash",
            messages=api_messages,
            temperature=0.7,
        )
        
        # Return content safely
        if response.choices and len(response.choices) > 0:
            content = response.choices[0].message.content
            if content:
                return content.strip()
            return "⚠️ I received an empty response from the AI. Let's try rephrasing your question!"
        else:
            return "⚠️ No responses were returned. Let's try asking again."
            
    except ValueError as e:
        return f"🔑 **Setup Required:** {str(e)}"
        
    except Exception as e:
        err_msg = str(e).lower()
        if "api key" in err_msg or "invalid key" in err_msg or "401" in err_msg:
            return (
                "🔑 **Authentication Error:** The API key in your `.env` file appears to be invalid. "
                "Please verify it in Google AI Studio and update your `.env` file."
            )
        elif "rate limit" in err_msg or "quota" in err_msg or "429" in err_msg:
            return (
                "⏳ **API Rate Limit Exceeded:** The free tier of Gemini is currently busy or the quota was reached. "
                "Please wait a moment and try sending your message again."
            )
        elif "connection" in err_msg or "network" in err_msg or "timeout" in err_msg or "unreachable" in err_msg:
            return (
                "🌐 **Network Error:** I'm unable to connect to the Gemini API. "
                "Please check your internet connection and try again."
            )
        else:
            return (
                f"🤖 **Oops! An error occurred:** {str(e)}\n\n"
                "Don't worry, this happens. Try checking your configurations or re-sending the message."
            )
