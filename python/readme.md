`# 🚀 How to Run the Project

## Prerequisites

- Python 3.10 or later installed
- pip installed



## Step 2: Navigate to the Project Directory

```bash
cd <project-folder>
```

## Step 3: Create a Virtual Environment (Optional but Recommended)

**macOS/Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

## Step 4: Install Dependencies

If a `requirements.txt` file is available:

```bash
pip install -r requirements.txt
```

If not, install Streamlit manually:

```bash
pip install streamlit
```

## Step 5: Run the Application

```bash
streamlit run app.py
```

## Step 6: Open the Application

After running the command, Streamlit will automatically start a local server.

Open your browser and visit:

```
http://localhost:8501
```

The application should now be running successfully.