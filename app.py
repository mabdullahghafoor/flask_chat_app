from flask import Flask
from extensions import db, socketio
from config import Config
from chat import chat_bp

app = Flask(__name__)
app.config.from_object(Config)

# --- Initialize extensions ---
db.init_app(app)
socketio.init_app(app)

# --- Register Blueprint ---
app.register_blueprint(chat_bp)


# --- Run App ---
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    socketio.run(app, debug=True)
