# PDF Question Answer System with RAG and MCP

Welcome to the beginner-friendly AI project! This project demonstrates how to use Python, Flask, LangChain, and a local FAISS Vector database to build a simple "Chat with your PDF" web application.

## Technologies Used
- **Python** (Backend Logic)
- **Flask** (Web Framework)
- **PyPDF2** (PDF Text Extraction)
- **LangChain** (AI Pipeline)
- **FAISS** (Local Vector Database)
- **OpenAI API** (LLM and Embeddings)
- **HTML/CSS** (Frontend UI)

## Folder Structure
```text
pdf_pa_project/pdf_qa_project/
│
├── app.py                   # Main Flask backend code
├── requirements.txt         # Project dependencies
├── .env                     # File holding your OpenAI API Key
├── README.md                # Project documentation (this file)
├── templates/               # HTML Files
│   ├── index.html
│   ├── upload.html
│   └── result.html
│
├── static/                  # CSS styling
│   └── style.css
│
├── uploads/                 # (Auto-created) Where PDFs are stored
└── vectorstore/             # (Auto-created) Where FAISS saves vector chunks
```

## Setup & Installation Guide

Follow these steps exactly in VS Code terminal:

### 1. Requirements
Make sure you have Python installed.

### 2. Add Your OpenAI API Key
1. Open the `.env` file in the project folder.
2. Replace `your_openai_api_key_here` with your actual OpenAI API Key.

### 3. Install Dependencies
In your VS Code terminal, navigate to the project directory and run:
```bash
pip install -r requirements.txt
```

### 4. Run the Project
Type the following command to start the Flask Web Server:
```bash
python app.py
```

### 5. Access the Website
Open your browser and type:
`http://127.0.0.1:5000/`

## Sample Input and Output
- **Step 1:** Go to the Upload page and upload a PDF about "History of the Internet".
- **Step 2:** The app extracts the text, creates small chunks, and vectors it cleanly into the FAISS database.
- **Step 3:** Go to the Questions page and type: "Who invented the World Wide Web?"
- **Step 4:** The AI retrieves the specific match from the FAISS database and utilizes LangChain OpenAI tools to respond:
**"🤖 AI Answer: According to the document, the World Wide Web was invented by Tim Berners-Lee in 1989."**
