from flask import render_template, request, session, redirect, url_for
from extensions import socketio, db
from flask_socketio import emit
from chat import chat_bp
from chat.models import Message
from datetime import datetime
import pytz

# --- Home Route ---
@chat_bp.route('/')
def home():
    return render_template('home.html')


# --- Username / Join Route ---
@chat_bp.route('/join', methods=['GET', 'POST'])
def join():
    if request.method == 'POST':
        username = request.form.get('username')
        if username:
            session['username'] = username
            return redirect(url_for('chat.room'))
    return render_template('username.html')


# --- Chat Room Route ---
@chat_bp.route('/room')
def room():
    """
    Loads the chat room and passes all previous messages to the template.
    """
    username = session.get('username')
    if not username:
        return redirect(url_for('chat.join'))

    # 💬 Load all previous messages (ordered by timestamp)
    messages = Message.query.order_by(Message.timestamp.asc()).all()

    return render_template('chat.html', username=username, messages=messages)


# --- Socket.IO Events ---
@socketio.on('send_message')
def handle_message(msg):
    from datetime import datetime

    username = session.get('username', 'Anonymous')
    pakistan_tz = pytz.timezone('Asia/Karachi')
    timestamp = datetime.now(pakistan_tz).strftime("%I:%M %p")  # Local time

    # 💾 Save message to the database
    message_entry = Message(username=username, content=msg)
    db.session.add(message_entry)
    db.session.commit()

    # 📤 Emit structured data with timestamp
    emit('receive_message', {
        'username': username,
        'content': msg,
        'timestamp': timestamp
    }, broadcast=True)

# --- Typing Indicator ---
@socketio.on('typing')
def handle_typing(data):
    """
    Broadcasts typing notification to all other connected users.
    """
    username = session.get('username', 'Someone')
    emit('show_typing', {'username': username}, broadcast=True, include_self=False)
