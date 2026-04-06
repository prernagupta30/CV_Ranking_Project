HOW TO RUN THIS PROJECT
-----------------------

Prerequisites:
- Python 3.11 (recommended)
- Ollama (https://ollama.com)
- ~7 GB disk space


Project Structure
-----------------
Your project folder should look like this:

Capstone_Project-CS[02]/Codebase/
    main.py
    dashboard.py
    config.py
    execution.txt
    job_description.txt   (you need to create this)
    resumes/              (you need to create this folder)
        resume1.pdf
        resume2.docx
        ...
    results/              (created automatically when you run main.py)
        resume_rankings.csv

Module files (already included):
  resume_parsing.py        - PDF/DOCX text extraction
  ollama_helpers.py        - Ollama API communication
  text_helpers.py          - Text processing utilities
  requirements_processing.py - JD requirement extraction
  skill_evaluation.py      - Resume skill matching
  feedback_generation.py   - LLM feedback generation
  assessment.py            - Score assessment helpers
  csv_export.py            - CSV export utility


Step 1: Setup your data
-----------------------
Before running anything, you need to add your input files:

a: Create job_description.txt in the Capstone_Project-CS[02]/Codebase folder
   Write the job description you want to match resumes against.

b: Create a folder called "resumes" in the Capstone_Project-CS[02]/Codebase folder
   Put your PDF or DOCX resume files inside this folder.


Step 2: Install Ollama
----------------------
Linux:
    curl -fsSL https://ollama.com/install.sh | sh

macOS:
    brew install ollama
    (or download from ollama.com)

Windows:
    Download from https://ollama.com/download/windows


Step 3: Pull the LLM models
---------------------------
    ollama pull gemma2:2b
    ollama pull llama3


Step 4: Go to the project folder
---------------------------------
Open terminal and navigate to the Codebase folder:

    cd Capstone_Project-CS[02]/Codebase

All commands below should be run from inside this folder.


Step 5: Create virtual environment (optional but recommended)
--------------------------------------------------------------
You can run everything in a virtual environment to keep packages isolated.

    python3.11 -m venv venv

Activate it:
    Linux/macOS:  source venv/bin/activate
    Windows:      venv\Scripts\activate

You'll see (venv) in your terminal when it's active.
To deactivate later, just type: deactivate


Step 6: Install Python packages
-------------------------------
    pip install PyPDF2 fpdf2 requests pandas scikit-learn pdfminer.six python-docx streamlit


Step 7: Start Ollama server
---------------------------
Open a terminal and run:
    ollama serve

Keep this terminal open. Open a NEW terminal for the next steps.


Step 8: Run the pipeline
------------------------
Make sure you have:
- job_description.txt in the Capstone_Project-CS[02]/Codebase folder
- resumes/ folder with your PDF/DOCX files

Then run:
    python main.py

Takes 5-15 min for 6 resumes on CPU.


Step 9: View results
--------------------
    streamlit run dashboard.py

Opens at http://localhost:8501


Troubleshooting
---------------

"No module named X"
- Run: pip install X

"No PDF/DOCX files found"
- Make sure resumes/ folder exists and has PDF or DOCX files inside

Ollama is slow
- Normal on CPU (15-60 sec per response for llama3)
- Use smaller model if needed
- GPU will speed things up automatically

"Request timed out"
- Increase timeout in ollama_helpers.py
- Check you have enough RAM (~5GB for llama3)

Dashboard shows nothing
- Run python main.py first
- Check results/resume_rankings.csv exists


Configuration Options
---------------------

Edit config.py to change these settings:

  RESUMES_DIR          - where resumes are (default: "./resumes")
  JOB_DESC_FILE        - job description file
  RESULTS_DIR          - output folder (default: "./results")
  OLLAMA_BASE_URL      - Ollama server (default: http://localhost:11434)
  LLM1_MODEL           - first model (default: gemma2:2b)
  LLM2_MODEL           - second model (default: llama3)
  W_LLM1, W_LLM2       - score weights (must sum to 1.0, default 0.4/0.6)
  NUM_LLM1_QUESTIONS   - questions for LLM1 (default: 5)
  NUM_LLM2_QUESTIONS   - questions for LLM2 (default: 10)


Alternative models
------------------
  LLM 1 options: gemma:2b, phi3:mini, qwen2.5:1.5b
  LLM 2 options: llama3.1:8b, mistral:7b, gemma2:9b
