from flask import Flask, render_template, request, jsonify
from main import agent_executor
from database import complaint_db
import markdown

app = Flask(__name__)

@app.route('/')
def index():
    """Complaint submission form."""
    return render_template('submit.html')

@app.route('/dashboard')
def dashboard():
    """Complaint tracking dashboard."""
    # Get all complaints
    complaints = complaint_db.get_all_complaints()
    
    # Get statistics
    stats = complaint_db.get_statistics()
    
    return render_template('dashboard.html', complaints=complaints, stats=stats)

@app.route('/submit_complaint', methods=['POST'])
def submit_complaint():
    """Handle complaint submission via form."""
    try:
        data = request.json
        
        # Build natural language query for the agent
        query = f"""
        I need to submit a complaint:
        Property Address: {data.get('property_address')}
        Tenant Name: {data.get('tenant_name')}
        Description: {data.get('description')}
        """
        
        # Invoke agent
        response = agent_executor.invoke({"input": query})
        output = response['output']
        
        # Convert Markdown to HTML
        output_html = markdown.markdown(output)
        
        return jsonify({'response': output_html})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/chat', methods=['POST'])
def chat():
    """Handle chat messages."""
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        # Invoke the agent
        response = agent_executor.invoke({"input": user_message})
        output = response['output']
        
        # Convert Markdown to HTML
        output_html = markdown.markdown(output)
        
        return jsonify({'response': output_html})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5005)
