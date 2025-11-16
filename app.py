import os
from flask import Flask, render_template, request, redirect, url_for, send_from_directory
from werkzeug.utils import secure_filename
from image_processor import analyze_panel_image

app = Flask(__name__)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Checks if the file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Renders the main upload page."""
    return render_template('index.html', analysis=None)

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handles the file upload and analysis."""
    if 'file' not in request.files:
        return redirect(request.url)
    
    file = request.files['file']
    
    if file.filename == '':
        return redirect(request.url)
    
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # --- Perform Analysis ---
        try:
            analysis_results = analyze_panel_image(filepath)
            
            # Pass results back to the template
            return render_template('index.html', 
                                   analysis=analysis_results, 
                                   filename=filename)
        except Exception as e:
            print(f"Error during analysis: {e}")
            return render_template('index.html', 
                                   analysis={'error': str(e)}, 
                                   filename=None)
    
    return redirect(request.url)

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    """Serves the uploaded image file to the webpage."""
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

if __name__ == '__main__':
    app.run(debug=True)