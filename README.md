# Prompt Grader

A Python-based Prompt Grader that evaluates AI prompts against predefined quality criteria. It helps users improve prompt engineering by analyzing prompts, assigning scores, identifying weaknesses, and providing actionable suggestions.

## Features

* Evaluate prompts across multiple quality dimensions.
* Assign scores based on predefined grading criteria.
* Identify strengths and weaknesses in prompts.
* Provide detailed feedback and improvement suggestions.
* Modular architecture for easy customization and extension.

## Project Structure

```text
Prompt-Grader/
│── app.py                 # Main application entry point
│── examiner.py            # Prompt evaluation logic
│── levels.py              # Scoring levels and grading criteria
│── runner.py              # Execution and workflow management
│── requirements.txt       # Python dependencies
│── .env.example           # Example environment variables
│── README.md              # Project documentation
```

## Installation

1. Clone the repository:

```bash
git clone https://github.com/Nandini-Daggu/Prompt-Grader.git
cd Prompt-Grader
```

2. Create a virtual environment (recommended):

```bash
python -m venv venv
```

3. Activate the virtual environment.

**Windows**

```bash
venv\Scripts\activate
```

**macOS/Linux**

```bash
source venv/bin/activate
```

4. Install the required dependencies:

```bash
pip install -r requirements.txt
```

5. Create a `.env` file using `.env.example` and add your API key.

## Usage

Run the application using:

```bash
python app.py
```

Follow the prompts or interface to submit prompts for evaluation and receive detailed feedback.

## Technologies Used

* Python
* OpenRouter API
* Environment variables using `python-dotenv`

## Future Improvements

* Web-based interface
* Support for multiple AI providers
* Export grading reports
* User authentication
* Prompt history and analytics

