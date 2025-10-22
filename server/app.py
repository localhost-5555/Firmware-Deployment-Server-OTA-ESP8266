import os
import json
import hashlib
from flask import Flask, request, redirect, url_for, send_file, jsonify, render_template
from werkzeug.utils import secure_filename

# --- Configuration ---
app = Flask(__name__)

# Config file path
CONFIG_FILE = 'config.json'
DEFAULT_VERSION = "1.0.0"

# Directory where firmware files are stored
UPLOAD_FOLDER = './firmware'
# The expected name for the firmware file
FIRMWARE_FILENAME = 'Firmware.bin'
FIRMWARE_PATH = os.path.join(UPLOAD_FOLDER, FIRMWARE_FILENAME)

# Create the upload directory if it doesn't exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- Utility Functions ---

def load_version():
    """Load version from config.json file. Returns default if file doesn't exist."""
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                config = json.load(f)
                return config.get('version', DEFAULT_VERSION)
        except Exception as e:
            print(f"Error loading config: {e}")
            return DEFAULT_VERSION
    return DEFAULT_VERSION

def save_version(version):
    """Save version to config.json file."""
    try:
        config = {'version': version}
        with open(CONFIG_FILE, 'w') as f:
            json.dump(config, f, indent=4)
        print(f"Version saved to config.json: {version}")
    except Exception as e:
        print(f"Error saving config: {e}")

def get_current_version():
    """Get the current version from config."""
    return load_version()

def calculate_sha256(filepath):
    """Calculates the SHA256 hash of a given file."""
    if not os.path.exists(filepath):
        return "File not found"
    
    sha256 = hashlib.sha256()
    try:
        with open(filepath, 'rb') as f:
            # Read and update hash string chunk by chunk
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256.update(byte_block)
        return sha256.hexdigest()
    except Exception as e:
        return f"Error calculating hash: {e}"

def get_file_status():
    """Checks file existence and gets its size and hash."""
    if os.path.exists(FIRMWARE_PATH):
        size_bytes = os.path.getsize(FIRMWARE_PATH)
        hash_value = calculate_sha256(FIRMWARE_PATH)
        return {
            'exists': True,
            'size': f"{size_bytes / 1024:.2f} KB ({size_bytes} bytes)",
            'hash': hash_value
        }
    return {
        'exists': False,
        'size': 'N/A',
        'hash': 'N/A'
    }

# --- Flask Routes ---

@app.route('/', methods=['GET'])
def index():
    """Displays the admin interface, current status, and upload form."""
    status = get_file_status()
    current_version = get_current_version()
    # Check if a message query parameter was passed (e.g., from a redirect after upload)
    print(request)
    message = request.args.get('message')
    
    return render_template('index.html', 
        current_version=current_version,
        firmware_path=FIRMWARE_PATH,
        firmware_filename=FIRMWARE_FILENAME,
        status=status,
        message=message
    )

@app.route('/upload', methods=['POST'])
def upload_firmware():
    """Handles the file upload, saves it, and renames it to the expected FIRMWARE_FILENAME."""
    
    # 1. Check if the post request has the file part
    if 'file' not in request.files:
        return redirect(url_for('index', message='Error: No file part in the request.'))
    
    file = request.files['file']
    
    # 2. Check if user did not select a file
    if file.filename == '':
        return redirect(url_for('index', message='Error: No selected file.'))
        
    if file:
        # Use secure_filename to sanitize the filename
        original_filename = secure_filename(file.filename)
        temp_filepath = os.path.join(UPLOAD_FOLDER, original_filename)
        
        try:
            # Save the uploaded file temporarily
            file.save(temp_filepath)
            
            # 3. Rename the file to the required name if it's different
            final_filepath = FIRMWARE_PATH
            version = original_filename.split(".bin")[0]
            
            if original_filename != FIRMWARE_FILENAME:
                # If the target file exists, remove it before renaming to avoid errors on Windows/Linux
                if os.path.exists(final_filepath):
                    os.remove(final_filepath)
                
                os.rename(temp_filepath, final_filepath)
                message = f"Success! File '{original_filename}' uploaded and renamed to '{FIRMWARE_FILENAME}'."
            else:
                message = f"Success! File '{FIRMWARE_FILENAME}' uploaded."
            
            # Save the version to config.json
            save_version(version)
            print(f'Updated version: {version}')
            return redirect(url_for('index', message=message))

        except Exception as e:
            # Clean up the temp file if the rename failed
            if os.path.exists(temp_filepath):
                os.remove(temp_filepath)
            return redirect(url_for('index', message=f"Upload Failed: {str(e)}"))

@app.route('/version')
def check_version():
    """Endpoint for devices to check the latest available version."""
    current_version = get_current_version()
    return jsonify({"version": current_version})

@app.route('/firmware')
def download_firmware():
    """Endpoint for devices to download the binary file."""
    if not os.path.exists(FIRMWARE_PATH):
        return jsonify({"error": "Firmware file not found on server."}), 404
        
    return send_file(
        FIRMWARE_PATH, 
        mimetype='application/octet-stream', 
        as_attachment=True,
        download_name=FIRMWARE_FILENAME
    )

if __name__ == '__main__':
    print(f"--- Firmware Server Started ---")
    print(f"Admin Interface available at: http://127.0.0.1:8080/")
    print(f"The firmware will be stored in: {os.path.abspath(UPLOAD_FOLDER)}")
    
    # Load version from config on startup
    current_version = get_current_version()
    print(f"Current firmware version: {current_version}")
    
    # Run the application using the host and port specified by the user
    app.run(host='0.0.0.0', port=8080, debug=True)