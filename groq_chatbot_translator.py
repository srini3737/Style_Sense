import streamlit as st
from groq import Groq
import time

# Page configuration
st.set_page_config(
    page_title="AI Assistant & Translator",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
    <style>
    /* Main background and theme */
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3a8a 0%, #312e81 100%);
    }
    
    [data-testid="stSidebar"] .css-1d391kg, [data-testid="stSidebar"] .st-emotion-cache-16idsys {
        color: white;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #ffffff;
        font-family: 'Helvetica Neue', sans-serif;
        font-weight: 700;
    }
    
    /* Chat messages */
    .stChatMessage {
        background-color: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 15px;
        margin: 10px 0;
        backdrop-filter: blur(10px);
    }
    
    /* Input boxes */
    .stTextInput > div > div > input, .stTextArea > div > div > textarea {
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
        border: 2px solid #667eea;
        color: #1a202c;
        font-size: 16px;
    }
    
    /* Buttons */
    .stButton > button {
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 25px;
        border: none;
        padding: 10px 30px;
        font-weight: 600;
        font-size: 16px;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
    }
    
    /* Select boxes */
    .stSelectbox > div > div {
        background-color: rgba(255, 255, 255, 0.9);
        border-radius: 10px;
    }
    
    /* Success/Info boxes */
    .stSuccess, .stInfo {
        background-color: rgba(255, 255, 255, 0.15);
        border-radius: 10px;
        backdrop-filter: blur(10px);
    }
    
    /* Cards */
    .feature-card {
        background: rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 25px;
        margin: 15px 0;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    
    /* Text styling */
    p, label, .stMarkdown {
        color: #ffffff;
    }
    
    /* Divider */
    hr {
        border-color: rgba(255, 255, 255, 0.3);
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'groq_api_key' not in st.session_state:
    st.session_state.groq_api_key = ""
if 'client' not in st.session_state:
    st.session_state.client = None

# Sidebar
with st.sidebar:
    st.markdown("### ⚙️ Configuration")
    st.markdown("---")
    
    # API Key input
    api_key = st.text_input(
        "🔑 Enter Groq API Key",
        type="password",
        value=st.session_state.groq_api_key,
        help="Get your API key from https://console.groq.com"
    )
    
    if api_key:
        st.session_state.groq_api_key = api_key
        st.session_state.client = Groq(api_key=api_key)
        st.success("✅ API Key configured!")
    else:
        st.warning("⚠️ Please enter your Groq API Key")
    
    st.markdown("---")
    
    # Model info
    st.markdown("### 🤖 Model Information")
    st.info("**Model:** Llama 3.3 70B Versatile\n\n**Provider:** Groq")
    
    st.markdown("---")
    
    # Instructions
    st.markdown("### 📖 How to Use")
    st.markdown("""
    1. **Chatbot Tab**: Have conversations with AI
    2. **Translator Tab**: Translate text between languages
    3. Enter your API key above to get started
    """)
    
    st.markdown("---")
    
    # Clear chat button
    if st.button("🗑️ Clear Chat History", use_container_width=True):
        st.session_state.chat_history = []
        st.rerun()

# Main content
st.markdown("<h1 style='text-align: center; margin-bottom: 0;'>🤖 AI Assistant & Language Translator</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 18px; color: #e0e0e0; margin-top: 10px;'>Powered by Groq Llama 3.3 70B</p>", unsafe_allow_html=True)
st.markdown("---")

# Create tabs
tab1, tab2 = st.tabs(["💬 Chatbot", "🌍 Language Translator"])

# Chatbot Tab
with tab1:
    st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
    st.markdown("### 💬 AI Chatbot Assistant")
    st.markdown("Ask me anything! I'm here to help with information, advice, or just a friendly conversation.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Type your message here...", key="chat_input"):
        if not st.session_state.groq_api_key:
            st.error("⚠️ Please enter your Groq API Key in the sidebar!")
        else:
            # Add user message to chat history
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            
            # Display user message
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get AI response
            with st.chat_message("assistant"):
                message_placeholder = st.empty()
                full_response = ""
                
                try:
                    # Create chat completion
                    chat_completion = st.session_state.client.chat.completions.create(
                        messages=[
                            {"role": m["role"], "content": m["content"]}
                            for m in st.session_state.chat_history
                        ],
                        model="llama-3.3-70b-versatile",
                        temperature=0.7,
                        max_tokens=2048,
                        stream=True
                    )
                    
                    # Stream the response
                    for chunk in chat_completion:
                        if chunk.choices[0].delta.content:
                            full_response += chunk.choices[0].delta.content
                            message_placeholder.markdown(full_response + "▌")
                    
                    message_placeholder.markdown(full_response)
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
                    full_response = f"Sorry, I encountered an error: {str(e)}"
                    message_placeholder.markdown(full_response)
            
            # Add assistant response to chat history
            st.session_state.chat_history.append({"role": "assistant", "content": full_response})

# Translator Tab
with tab2:
    st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
    st.markdown("### 🌍 Language Translator")
    st.markdown("Translate text between multiple languages with high accuracy.")
    st.markdown("</div>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        source_lang = st.selectbox(
            "Source Language",
            ["Auto-Detect", "English", "Spanish", "French", "German", "Italian", "Portuguese", 
             "Russian", "Chinese", "Japanese", "Korean", "Arabic", "Hindi", "Turkish", "Dutch"],
            index=0
        )
    
    with col2:
        target_lang = st.selectbox(
            "Target Language",
            ["Spanish", "English", "French", "German", "Italian", "Portuguese", 
             "Russian", "Chinese", "Japanese", "Korean", "Arabic", "Hindi", "Turkish", "Dutch"],
            index=0
        )
    
    # Text input for translation
    text_to_translate = st.text_area(
        "Enter text to translate:",
        height=150,
        placeholder="Type or paste your text here..."
    )
    
    col_btn1, col_btn2, col_btn3 = st.columns([1, 1, 2])
    
    with col_btn1:
        translate_button = st.button("🔄 Translate", use_container_width=True)
    
    with col_btn2:
        clear_button = st.button("🗑️ Clear", use_container_width=True)
    
    if clear_button:
        st.rerun()
    
    if translate_button:
        if not st.session_state.groq_api_key:
            st.error("⚠️ Please enter your Groq API Key in the sidebar!")
        elif not text_to_translate:
            st.warning("⚠️ Please enter some text to translate!")
        else:
            with st.spinner("🔄 Translating..."):
                try:
                    # Create translation prompt
                    if source_lang == "Auto-Detect":
                        translation_prompt = f"Translate the following text to {target_lang}. Only provide the translation, nothing else:\n\n{text_to_translate}"
                    else:
                        translation_prompt = f"Translate the following text from {source_lang} to {target_lang}. Only provide the translation, nothing else:\n\n{text_to_translate}"
                    
                    # Get translation
                    chat_completion = st.session_state.client.chat.completions.create(
                        messages=[
                            {
                                "role": "system",
                                "content": "You are a professional translator. Provide accurate translations without any additional commentary or explanation."
                            },
                            {
                                "role": "user",
                                "content": translation_prompt
                            }
                        ],
                        model="llama-3.3-70b-versatile",
                        temperature=0.3,
                        max_tokens=2048
                    )
                    
                    translation = chat_completion.choices[0].message.content
                    
                    # Display result in a nice card
                    st.markdown("<div class='feature-card'>", unsafe_allow_html=True)
                    st.markdown("#### ✅ Translation Result:")
                    st.markdown(f"<div style='background: rgba(255, 255, 255, 0.15); padding: 20px; border-radius: 10px; font-size: 18px;'>{translation}</div>", unsafe_allow_html=True)
                    st.markdown("</div>", unsafe_allow_html=True)
                    
                    # Copy button simulation
                    st.code(translation, language=None)
                    
                except Exception as e:
                    st.error(f"❌ Translation Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: #e0e0e0;'>Made with ❤️ using Streamlit & Groq API | Llama 3.3 70B Versatile</p>", unsafe_allow_html=True)
