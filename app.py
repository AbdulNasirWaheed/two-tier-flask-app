from flask import Flask, render_template, request, jsonify
import pymysql
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# MySQL Configuration from environment variables
app.config['MYSQL_HOST'] = os.getenv('DB_HOST', 'localhost')
app.config['MYSQL_USER'] = os.getenv('DB_USER', 'root')
app.config['MYSQL_PASSWORD'] = os.getenv('DB_PASSWORD', 'new_password')  # Update with your password
app.config['MYSQL_DB'] = os.getenv('DB_NAME', 'message_db')
app.config['MYSQL_PORT'] = int(os.getenv('DB_PORT', 3306))

def get_db_connection():
    """Create a MySQL database connection"""
    try:
        connection = pymysql.connect(
            host=app.config['MYSQL_HOST'],
            user=app.config['MYSQL_USER'],
            password=app.config['MYSQL_PASSWORD'],
            database=app.config['MYSQL_DB'],
            port=app.config['MYSQL_PORT'],
            charset='utf8mb4',
            cursorclass=pymysql.cursors.DictCursor
        )
        return connection
    except Exception as e:
        print(f"Database connection error: {e}")
        return None

@app.route('/', methods=['GET'])
def index():
    conn = get_db_connection()
    messages = []
    if conn:
        try:
            with conn.cursor() as cursor:
                cursor.execute('SELECT * FROM messages ORDER BY created_at DESC')
                messages = cursor.fetchall()
        except Exception as e:
            print(f"Query error: {e}")
        finally:
            conn.close()
    return render_template('index.html', messages=messages)

@app.route('/submit', methods=['POST'])
def submit_message():
    """Handle AJAX POST request from the form"""
    message = request.form.get('new_message')  # Note: 'new_message' from your HTML
    print(f"Received message: {message}")  # Debug log
    
    if message and message.strip():
        conn = get_db_connection()
        if conn:
            try:
                with conn.cursor() as cursor:
                    cursor.execute('INSERT INTO messages (message) VALUES (%s)', (message.strip(),))
                    conn.commit()
                
                # Return success response
                return jsonify({
                    'success': True,
                    'message': message.strip()
                })
            except Exception as e:
                print(f"Insert error: {e}")
                return jsonify({'success': False, 'error': str(e)}), 500
            finally:
                conn.close()
        else:
            return jsonify({'success': False, 'error': 'Database connection failed'}), 500
    else:
        return jsonify({'success': False, 'error': 'Message cannot be empty'}), 400

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
