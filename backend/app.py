from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import mysql.connector
import os
from datetime import datetime
import logging

app = Flask(__name__)
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Database configuration
DB_CONFIG = {
    'host': 'database-1.cp2mmsu0cmj4.ap-south-2.rds.amazonaws.com',
    'user': 'admin',  # Replace with your RDS username
    'password': 'your_password',  # Replace with your RDS password
    'database': 'feedback_db'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        return connection
    except mysql.connector.Error as err:
        logger.error(f"Database connection error: {err}")
        return None

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'healthy', 'timestamp': datetime.now().isoformat()})

@app.route('/feedback', methods=['POST'])
def submit_feedback():
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['name', 'email', 'feedback']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Connect to database
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cursor = connection.cursor()
        
        # Insert feedback
        query = """
        INSERT INTO feedback (name, email, feedback, created_at) 
        VALUES (%s, %s, %s, %s)
        """
        values = (data['name'], data['email'], data['feedback'], datetime.now())
        
        cursor.execute(query, values)
        connection.commit()
        
        feedback_id = cursor.lastrowid
        
        cursor.close()
        connection.close()
        
        logger.info(f"Feedback submitted successfully with ID: {feedback_id}")
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'feedback_id': feedback_id
        }), 201
        
    except Exception as e:
        logger.error(f"Error submitting feedback: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/feedback', methods=['GET'])
def get_feedback():
    try:
        connection = get_db_connection()
        if not connection:
            return jsonify({'error': 'Database connection failed'}), 500
        
        cursor = connection.cursor(dictionary=True)
        cursor.execute("SELECT * FROM feedback ORDER BY created_at DESC LIMIT 10")
        feedback_list = cursor.fetchall()
        
        cursor.close()
        connection.close()
        
        return jsonify({'feedback': feedback_list}), 200
        
    except Exception as e:
        logger.error(f"Error retrieving feedback: {str(e)}")
        return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)

