# Conversational Chatbot

A Conversational Chatbot (Chain of Thoughts) using **LangGraph** and **Google Gemini 2.0** integrated with **FastAPI** backend and **Streamlit** frontend.

---

## **Folder Structure**

---

## **Setup Instructions**

1. **Clone the repository**

```bash
git clone <repository-url>
cd "Conversational Chatbot"
```

2. **Create a virtual environment**
   
```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

3.**Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Set your Google API key**

Create a .env file in the root:
```bash
GOOGLE_API_KEY=YOUR_GOOGLE_API_KEY
```

5. **Run the backend API**

```bash
cd backend
uvicorn app:app --reload
```

6. **Run the frontend**

```bash
cd frontend
streamlit run frontend.py
```

Usage
Open the Streamlit app in your browser.

Type a message in the input box.

The chatbot will respond using Google Gemini 2.0.

Backend runs on FastAPI at http://127.0.0.1:8000/chat.

API key is stored securely in .env.

Chat history is maintained in Streamlit session state.
