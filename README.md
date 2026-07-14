# 🎓 Study Buddy AI

Study Buddy AI is an interactive, premium learning assistant built using **Streamlit** and powered by the **Google Gemini API** (using the OpenAI-compatible endpoint). 

The application behaves as a supportive, encouraging study partner. It translates complex ideas into simple terms using real-world analogies, outputs runnable, commented code blocks for programming, formats theory questions in formal structures, and provides dynamic interactive quizzes.

---

## 🛠️ Tech Stack & Features

- **Frontend:** Streamlit
- **AI Engine:** Google Gemini (`gemini-2.5-flash` free tier) via OpenAI Python SDK
- **Modern UI Styling:** Styled with custom CSS variables, gradient headers, interactive chips, rounded chat bubbles, and micro-animations.
- **6 Special Modes:**
  - 📖 **Explain Topic:** Analogy-driven plain language explanations.
  - 📝 **Quiz Me:** Single-question interactive multiple choice quizzes.
  - 🎯 **Practice Questions:** Formatted answers mapped to official exam structures (Definition, Example, Advantages, Applications, Conclusion).
  - 📄 **Summarize Notes:** Clean, high-yield bullet point summaries.
  - 💻 **Debug Code:** Syntax-highlighted code reviews and clean replacements.
  - 📅 **Study Plan:** Structured hours/weeks study tracks.
- **Progress Tracking:** Interactive sidebar checklist tracking subjects covered during the session.
- **Data Export:** Export and download the chat history log in one click.

---

## 🚀 Getting Started

Follow these steps to run the application locally on your computer:

### 1. Clone or Navigate to the Directory
Make sure you are in the project folder:
```bash
cd study-buddy
```

### 2. Create a Virtual Environment
It is highly recommended to isolate your dependencies using a virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
Install all required libraries specified in the `requirements.txt`:
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
1. Duplicate `.env.example` and rename it to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` in a text editor and replace `your_gemini_api_key_here` with your actual Google Gemini API key.
   - *Get a free API key from [Google AI Studio](https://aistudio.google.com/).*

### 5. Run the Application
Start the Streamlit development server:
```bash
streamlit run app.py
```

This will automatically open the application in your default web browser (usually at `http://localhost:8501`).

---

## 📂 Project Structure

```text
study-buddy/
├── app.py              # Main Streamlit application and layout
├── requirements.txt    # Python library dependencies
├── prompts.py          # Core system instructions and mode presets
├── styles.css          # Custom aesthetic modifications
├── utils.py            # API client initialization and response wrapper
├── .env.example        # Environment file template
└── README.md           # Instructions and documentation
```
