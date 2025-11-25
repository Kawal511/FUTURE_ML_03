from flask import Flask, render_template_string, request, jsonify
from rapidfuzz import fuzz
import time

# Initialize Flask app
app = Flask(__name__)

# Knowledge Base - FAQ responses
FAQ = {
    "refund": "To request a refund, please visit our Returns Center. We accept returns within 30 days of purchase.",
    "cancel": "You can cancel an order by visiting 'My Orders' > 'Cancel Order' in your account.",
    "late": "We apologize for the delay. Standard shipping typically takes 3-5 business days.",
    "delay": "We apologize for the delay. Standard shipping typically takes 3-5 business days.",
    "damage": "We're sorry about the damaged item! Please send a photo to support@company.com for a replacement.",
    "billing": "For billing issues, please verify your payment method in Account Settings or contact support@company.com.",
    "shipping": "We offer Standard shipping (3-5 days) and Express shipping (1-2 days).",
    "hours": "Our support team is available 24/7 to assist you.",
    "contact": "You can reach us at support@company.com or call 1-800-SUPPORT.",
    "hello": "Hi there! 👋 How can I help you today?",
    "hi": "Hello! 👋 I'm here to help with your questions.",
    "bye": "Goodbye! Have a great day! 👋",
    "thank": "You're welcome! Feel free to ask if you need anything else.",
    "return": "To return an item, visit our Returns Center. Returns are accepted within 30 days.",
    "track": "You can track your order in 'My Orders' section using your order number.",
    "password": "To reset your password, click 'Forgot Password' on the login page.",
    "account": "For account-related issues, please visit Account Settings or contact support@company.com.",
    "payment": "We accept credit cards, debit cards, PayPal, and other secure payment methods.",
    "warranty": "Most products come with a 1-year manufacturer warranty. Check your product details for specifics.",
}

def get_response(user_input):
    """
    Generate a response based on user input using fuzzy matching.
    
    Args:
        user_input (str): The user's message
        
    Returns:
        str: The bot's response
    """
    if not user_input or not user_input.strip():
        return "Please say something! I'm here to help."
    
    user_input_lower = user_input.lower().strip()
    
    # Direct keyword matching (exact substring match)
    for keyword, response in FAQ.items():
        if keyword in user_input_lower:
            return response
    
    # Fuzzy matching for similar words
    best_match = None
    highest_score = 0
    
    for keyword in FAQ.keys():
        score = fuzz.partial_ratio(keyword, user_input_lower)
        if score > highest_score:
            highest_score = score
            best_match = keyword
    
    # Return best match if confidence is high enough
    if best_match and highest_score > 75:
        return FAQ[best_match]
    
    # Default fallback response
    return ("I'm not sure I understand. Try asking about:\n"
            "• Refunds & Returns\n"
            "• Shipping & Tracking\n"
            "• Order Cancellations\n"
            "• Billing & Payments\n"
            "• Account Issues")

# HTML Template with File Upload
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Customer Support Bot</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .main-container {
            max-width: 800px;
            margin: 0 auto;
            height: 90vh;
        }
        .chat-section {
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            display: flex;
            flex-direction: column;
            overflow: hidden;
            height: 100%;
        }
        .header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 20px;
            text-align: center;
        }
        .header h1 { font-size: 28px; margin-bottom: 5px; }
        .header p { font-size: 13px; opacity: 0.9; }
        .chat-container {
            flex: 1;
            overflow-y: auto;
            padding: 20px;
            background: #f7f7f7;
        }
        .message {
            margin-bottom: 15px;
            display: flex;
            align-items: flex-start;
            animation: slideIn 0.3s ease;
        }
        @keyframes slideIn {
            from { opacity: 0; transform: translateY(10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        .message.user { justify-content: flex-end; }
        .message-content {
            max-width: 70%;
            padding: 12px 18px;
            border-radius: 18px;
            word-wrap: break-word;
            white-space: pre-wrap;
        }
        .message.user .message-content {
            background: #667eea;
            color: white;
            border-bottom-right-radius: 4px;
        }
        .message.bot .message-content {
            background: white;
            color: #333;
            border-bottom-left-radius: 4px;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .avatar {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 20px;
            margin: 0 10px;
            flex-shrink: 0;
        }
        .message.user .avatar { background: #764ba2; order: 2; }
        .message.bot .avatar { background: #ff6b6b; order: 1; }
        .timing {
            font-size: 11px;
            color: #999;
            margin-top: 5px;
            font-style: italic;
        }
        .input-container {
            padding: 20px;
            background: white;
            border-top: 1px solid #e0e0e0;
        }
        .input-row {
            display: flex;
            gap: 10px;
            align-items: center;
            margin-bottom: 10px;
        }
        .input-container input[type="text"] {
            flex: 1;
            padding: 12px 18px;
            border: 2px solid #e0e0e0;
            border-radius: 25px;
            font-size: 15px;
            outline: none;
            transition: border 0.3s;
        }
        .input-container input[type="text"]:focus { border-color: #667eea; }
        .btn {
            padding: 12px 25px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 25px;
            font-size: 15px;
            cursor: pointer;
            transition: transform 0.2s;
        }
        .btn:hover { transform: translateY(-2px); }
        .btn:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            transform: none;
        }
        .btn-secondary {
            background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        }
        .loading {
            display: none;
            text-align: center;
            padding: 10px;
            color: #667eea;
            font-weight: bold;
        }
        .loading.active { display: block; }
        .clear-btn {
            padding: 8px 16px;
            background: #dc3545;
            color: white;
            border: none;
            border-radius: 20px;
            cursor: pointer;
            font-size: 13px;
            transition: transform 0.2s;
        }
        .clear-btn:hover { 
            background: #c82333; 
            transform: translateY(-2px);
        }
        .info-box {
            background: #e7f3ff;
            border-left: 4px solid #667eea;
            padding: 15px;
            margin: 10px 20px;
            border-radius: 8px;
            font-size: 14px;
        }
        .info-box h4 {
            margin: 0 0 10px 0;
            color: #667eea;
        }
        .info-box ul {
            margin: 5px 0 0 20px;
            padding: 0;
        }
        .info-box li {
            margin: 5px 0;
        }
        @media (max-width: 768px) {
            .main-container {
                height: auto;
                min-height: 90vh;
            }
            .message-content {
                max-width: 85%;
            }
        }
    </style>
</head>
<body>
    <div class="main-container">
        <div class="chat-section">
            <div class="header">
                <h1>🤖 Customer Support Bot</h1>
                <p>AI-Powered Support Assistant - Available 24/7</p>
            </div>
            
            <!-- Info Box -->
            <div class="info-box">
                <h4>💡 I can help you with:</h4>
                <ul>
                    <li>Refunds & Returns</li>
                    <li>Order Cancellations</li>
                    <li>Shipping & Tracking</li>
                    <li>Billing & Payments</li>
                    <li>Account Issues</li>
                </ul>
            </div>
            
            <div class="chat-container" id="chatContainer">
                <div class="message bot">
                    <div class="avatar">🤖</div>
                    <div class="message-content">
                        <p>Hi! I'm your Customer Support Assistant. Ask me anything about orders, shipping, refunds, or account issues!</p>
                    </div>
                </div>
            </div>
            
            <div class="loading" id="loading">
                🤔 Thinking...
            </div>
            
            <div class="input-container">
                <div class="input-row">
                    <input type="text" id="userInput" placeholder="Type your question here..." 
                           onkeypress="handleKeyPress(event)" autofocus>
                    <button class="btn" onclick="sendMessage()" id="sendBtn">Send 🚀</button>
                    <button class="clear-btn" onclick="clearChat()">Clear</button>
                </div>
            </div>
        </div>
    </div>

    <script>
        let messageHistory = [];
        
        async function sendMessage() {
            const input = document.getElementById('userInput');
            const message = input.value.trim();
            if (!message) return;
            
            addMessage(message, 'user');
            input.value = '';
            
            const loading = document.getElementById('loading');
            const sendBtn = document.getElementById('sendBtn');
            loading.classList.add('active');
            sendBtn.disabled = true;
            
            try {
                const response = await fetch('/chat', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ message: message })
                });
                
                const data = await response.json();
                addMessage(data.response, 'bot');
                
            } catch (error) {
                addMessage('Sorry, I encountered an error. Please try again.', 'bot');
                console.error('Error:', error);
            } finally {
                loading.classList.remove('active');
                sendBtn.disabled = false;
            }
        }
        
        function addMessage(text, sender, timing = '') {
            const container = document.getElementById('chatContainer');
            const messageDiv = document.createElement('div');
            messageDiv.className = `message ${sender}`;
            
            const avatar = document.createElement('div');
            avatar.className = 'avatar';
            avatar.textContent = sender === 'user' ? '👤' : '🤖';
            
            const contentDiv = document.createElement('div');
            contentDiv.className = 'message-content';
            contentDiv.textContent = text;
            
            if (timing) {
                const timingDiv = document.createElement('div');
                timingDiv.className = 'timing';
                timingDiv.textContent = timing;
                contentDiv.appendChild(timingDiv);
            }
            
            messageDiv.appendChild(avatar);
            messageDiv.appendChild(contentDiv);
            container.appendChild(messageDiv);
            
            container.scrollTop = container.scrollHeight;
            
            messageHistory.push({ text, sender, timing });
        }
        
        function clearChat() {
            const container = document.getElementById('chatContainer');
            container.innerHTML = '';
            messageHistory = [];
            
            // Add welcome message back
            const welcomeDiv = document.createElement('div');
            welcomeDiv.className = 'message bot';
            welcomeDiv.innerHTML = `
                <div class="avatar">🤖</div>
                <div class="message-content">
                    Hi! I'm your Customer Support Assistant. Ask me anything about orders, shipping, refunds, or account issues!
                </div>
            `;
            container.appendChild(welcomeDiv);
        }
        
        function handleKeyPress(event) {
            if (event.key === 'Enter') {
                sendMessage();
            }
        }
    </script>
</body>
</html>
"""

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE)

@app.route('/chat', methods=['POST'])
def chat():
    """
    Handle chat messages from the user.
    
    Returns:
        JSON response with bot's reply and timing information
    """
    try:
        data = request.json
        message = data.get('message', '')
        
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        start_time = time.time()
        response = get_response(message)
        response_time = round((time.time() - start_time) * 1000, 2)  # Convert to milliseconds
        
        return jsonify({
            'response': response,
            'response_time_ms': response_time
        })
        
    except Exception as e:
        app.logger.error(f"Error in chat endpoint: {str(e)}")
        return jsonify({
            'response': 'Sorry, I encountered an error. Please try again or contact support@company.com.',
            'response_time_ms': 0
        }), 500

if __name__ == '__main__':
    print("=" * 50)
    print("🤖 Customer Support Chatbot")
    print("=" * 50)
    print("✅ Server running at: http://127.0.0.1:5000")
    print("📝 Press Ctrl+C to stop the server")
    print("=" * 50)
    app.run(host='127.0.0.1', port=5000, debug=True)
