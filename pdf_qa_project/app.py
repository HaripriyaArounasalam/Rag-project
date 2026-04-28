import os
import shutil
from flask import Flask, render_template, request, redirect, url_for, flash
import PyPDF2
# LangChain Imports
from langchain_community.vectorstores import FAISS
from langchain_community.llms import Ollama
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA

app = Flask(__name__)
# Secret key for flashing messages securely
app.secret_key = 'super_secret_beginner_key'
# Configuration for folders
UPLOAD_FOLDER = 'uploads'
VECTORSTORE_FOLDER = 'vectorstore'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(VECTORSTORE_FOLDER, exist_ok=True)

# Initialize embeddings (used for both creating and searching the vector database)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def extract_text_from_pdf(pdf_path):
    """Reads a PDF file and extracts text from all of its pages."""
    text = ""
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            for page in reader.pages:
                extracted = page.extract_text()
                if extracted:
                    text += extracted
    except Exception as e:
        print(f"Error reading PDF: {e}")
    return text

def process_and_store_pdf(pdf_path):
    """Extracts text, splits it into chunks, and stores into FAISS vector database."""
    # 1. Extract text from the PDF
    raw_text = extract_text_from_pdf(pdf_path)
    if not raw_text:
        return False
        
    # 2. Split text into small chunks
    # This prevents sending too much text to the LLM at once
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_text(raw_text)
    
    # 3. Create Vector Database using FAISS (MCP Architecture)
    # This converts text chunks to mathematical vectors and stores them
    vector_store = FAISS.from_texts(chunks, embeddings)
    
    # Save the vector store locally for quick access later
    vector_store.save_local(VECTORSTORE_FOLDER)
    return True

@app.route('/', methods=['GET', 'POST'])
def login():
    """Route for the Login page"""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'admin' and password == '1234':
            return redirect(url_for('home'))
        else:
            flash('Invalid credentials. Please try again.', 'error')
    return render_template('login.html')

@app.route('/dashboard')
def home():
    """Route for the Home page"""
    return render_template('index.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload_file():
    """Route to handle PDF uploads"""
    if request.method == 'POST':
        # Check if the post request has the file part
        if 'pdf_file' not in request.files:
            flash('No file selected', 'error')
            return redirect(request.url)
            
        file = request.files['pdf_file']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(request.url)
            
        # Ensure it's a PDF
        if file and file.filename.endswith('.pdf'):
            # Save the file to our local uploads folder
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)
            
            # Process the PDF and create the FAISS database
            success = process_and_store_pdf(file_path)
            if success:
                flash('File successfully uploaded and processed!', 'success')
                return redirect(url_for('result'))
            else:
                flash('Error extracting text from PDF.', 'error')
                return redirect(request.url)
        else:
            flash('Only PDF files are allowed!', 'error')
            return redirect(request.url)
            
    return render_template('upload.html')

@app.route('/result', methods=['GET', 'POST'])
def result():
    """Route for asking questions and displaying the result"""
    answer = None
    question = None
    
    if request.method == 'POST':
        question = request.form.get('question')
        
        # Check if vectorstore exists
        if os.path.exists(os.path.join(VECTORSTORE_FOLDER, "index.faiss")) and question:
            try:
                # 1. Load the existingFAISS local database
                vector_store = FAISS.load_local(VECTORSTORE_FOLDER, embeddings, allow_dangerous_deserialization=True)
                
                # 2. Retrieve the most relevant chunks of text
                retriever = vector_store.as_retriever(search_kwargs={"k": 3})
                
                # 3. Setup LLM to generate answers
                llm = Ollama(model="phi3")
                
                # 4. Chain them together
                qa_chain = RetrievalQA.from_chain_type(
                    llm=llm, 
                    chain_type="stuff", 
                    retriever=retriever
                )
                # 5. Get the Final Answer
                response = qa_chain.invoke(question)
                answer = response.get('result', "No answer generated.")
            except Exception as e:
                answer = f"An error occurred: {str(e)}."
        else:
            flash('Please upload a PDF first!', 'error')
            return redirect(url_for('upload_file'))
            
    return render_template('result.html', question=question, answer=answer)

if __name__ == '__main__':
    # Run the web application
    app.run(debug=True)
