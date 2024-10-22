import os
from PIL import Image
from flask import Flask, render_template, request, send_from_directory, redirect, url_for, session
from ML_script import ML_main, tr, retFP

app = Flask(__name__, template_folder='templates')
app.secret_key = 'your_secret_key'  # Replace with a secure key

# Set the upload folder
app.config['UPLOAD'] = 'uploads'

# Ensure the upload directory exists
if not os.path.exists(app.config['UPLOAD']):
    os.makedirs(app.config['UPLOAD'])

# Set the PIN
# PIN = '123123'

@app.route('/')
def index():
    # if 'authenticated' in session and session['authenticated']:
    #     return render_template('index.html')
    # return redirect(url_for('pin_entry'))        
    return render_template('index.html')

# @app.route('/pin', methods=['GET', 'POST'])
# def pin_entry():
#     if request.method == 'POST':
#         entered_pin = request.form.get('pin')
#         if entered_pin == PIN:
#             session['authenticated'] = True
#             return redirect(url_for('index'))
#         else:
#             return "Incorrect PIN, please try again."
#
#     return render_template('pin_entry.html')

@app.route('/upload', methods=['POST'])
def upload():
    # if 'authenticated' not in session or not session['authenticated']:
    #     return redirect(url_for('pin_entry'))

    if 'image' not in request.files:
        return 'No file passed'

    file = request.files['image']

    if file.filename == '':
        return 'No selected file'

    # Overwrite the filename with "input.jpg"
    filename = "input.jpg"
    file_path = os.path.join(app.config['UPLOAD'], filename)

    # Save the uploaded image
    file.save(file_path)

    # Run the script to process the image
    # ML_main() 
    tr()
    found_page = retFP() #pass page number to translation page

    # Read the content of translation.txt
    translation_path = 'translation.txt'  # Assuming 'translation.txt' is the correct path
    if os.path.exists(translation_path):
        with open(translation_path, 'r', encoding='utf-8') as f:
            translation_text = f.read().replace('\n', '<br>')
    else:
        translation_text = "No translation found."

    return render_template('translation_page.html', img=filename, translation=translation_text, found_page=found_page)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD'], filename)

if __name__ == '__main__':
    # Run the app in debug mode
    # app.run(debug=True)
    app.run(host='0.0.0.0', debug=True)
