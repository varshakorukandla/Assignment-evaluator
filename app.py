from flask import Flask, render_template, request, send_file
import os
from utils import extract_text, evaluate_topics, check_originality

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/', methods=['GET', 'POST'])
def index():
    feedback = None
    originality = None
    originality_message = None

    if request.method == 'POST':
        if 'assignment' not in request.files:
            return render_template('index.html', feedback="No file uploaded!", originality=None)

        file = request.files['assignment']

        if file.filename == '':
            return render_template('index.html', feedback="No file selected!", originality=None)

        if file:
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)

            assignment_text = extract_text(file_path)

            feedback = evaluate_topics(assignment_text)
            originality_score = check_originality(assignment_text)

            if originality_score is not None:
                originality = originality_score
                if originality >= 80:
                    originality_message = "Highly Original ✅"
                elif originality >= 50:
                    originality_message = "Moderately Original ⚠️"
                else:
                    originality_message = "Possible Plagiarism ❌"
            else:
                originality_message = "Could not determine originality."

            with open('feedback.txt', 'w', encoding='utf-8') as f:
                for topic, info in feedback.items():
                    f.write(f"{topic}: {'✅ Present' if info['present'] else '❌ Missing'}\n")
                f.write(f"\nOriginality Score: {originality}%\n")
                f.write(f"{originality_message}\n")

            return render_template(
                'index.html',
                feedback=feedback,
                originality=originality,
                originality_message=originality_message
            )

    return render_template('index.html', feedback=None, originality=None)

@app.route('/download-feedback')
def download_feedback():
    return send_file('feedback.txt', as_attachment=True)

if __name__ == '__main__':
    app.run(debug=True)
