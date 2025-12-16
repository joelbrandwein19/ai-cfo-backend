from flask import Flask, request, jsonify
from flask_cors import CORS
import pandas as pd
import openai
import io

app = Flask(__name__)
CORS(app)  # Lets your website frontend talk to this backend

# 🔑 Your OpenAI API key goes here (you can insert it later securely)
openai.api_key = "sk-your-api-key-here"

@app.route('/')
def home():
    return 'AI CFO Backend is running!'

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'file' not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files['file']
    ext = file.filename.split('.')[-1]

    # Read Excel or CSV file into a DataFrame
    try:
        if ext == 'csv':
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        # Get the top 10 rows to send to GPT
        preview = df.head(10).to_csv(index=False)
    except Exception as e:
        return jsonify({"error": f"File parsing failed: {str(e)}"}), 500

    # System instruction to GPT
    system_prompt = """You are a financial analyst AI trained to review uploaded financial statements.
Your job is to:
- Identify key trends, variances, and financial risks
- Think like a CFO
- Provide findings, KPI summaries, and strategic commentary
"""

    # This is the user's uploaded data (sampled)
    user_prompt = f"""Here is a sample of the uploaded financial data:

{preview}

Please analyze and provide:
1. Key findings
2. KPI analysis
3. Variance commentary
4. CFO-level insights"""

    try:
        response = openai.ChatCompletion.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ]
        )
        output = response['choices'][0]['message']['content']
        return jsonify({"analysis": output})

    except Exception as e:
        return jsonify({"error": f"AI processing failed: {str(e)}"}), 500
