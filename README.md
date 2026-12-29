\# LLM Chatbot with PDF RAG



\## Project Overview

An AI-powered chatbot built using Python, Streamlit, and Google's Gemini API. It allows users to chat with an AI model, upload PDF documents, and ask questions based on the uploaded document using Retrieval-Augmented Generation (RAG).



\## Features

\- AI chatbot powered by Google Gemini.

\- PDF upload and text extraction.

\- RAG-based question answering using BM25 retrieval.

\- Source page references for PDF-based answers.

\- Chat history stored in SQLite.

\- Create, rename, search, and delete conversations.

\- Download chat conversations as text.

\- Remove uploaded PDF documents.



\## Technologies Used

\- Python

\- Streamlit

\- Google Gemini API

\- SQLite

\- PyPDF

\- BM25 (rank-bm25)

\- python-dotenv



\## Project Structure

```text

LLM\_Chatbot/

├── app.py

├── chatbot.py

├── database.py

├── requirements.txt

├── README.md

├── chat\_history.db

├── documents/

│   └── ai-engineer-five-projects.pdf

└── rag/

&#x20;   ├── pdf\_reader.py

&#x20;   └── retriever.py

```



\## Setup Instructions



\### 1. Clone or download the project

Open the project folder in Command Prompt.



\### 2. Create a virtual environment

```bash

python -m venv venv

```



\### 3. Activate the virtual environment

```bash

venv\\Scripts\\activate

```



\### 4. Install dependencies

```bash

pip install -r requirements.txt

```



\### 5. Configure the Gemini API key

Create a `.env` file in the project root:



```env

GEMINI\_API\_KEY=your\_api\_key\_here

```



Replace `your\_api\_key\_here` with your own Gemini API key.



\### 6. Run the application

```bash

streamlit run app.py

```



The application will open in your browser.



\## How to Use

1\. Start the Streamlit application.

2\. Start a new chat or select an existing conversation.

3\. Upload a PDF document from the sidebar.

4\. Click \*\*Process PDF\*\*.

5\. Ask questions related to the uploaded PDF.

6\. View answers and their source page references.

7\. Manage or download your chat history.



\## Data Storage

Chat conversations are stored locally in an SQLite database (`chat\_history.db`).



\## Note

\- A valid Google Gemini API key is required.

\- PDF answers depend on the text extracted from the uploaded document.

\- The application runs locally using Streamlit.



