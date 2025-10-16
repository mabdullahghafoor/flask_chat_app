from flask import Blueprint

# Single consistent blueprint
chat_bp = Blueprint('chat', __name__, template_folder='templates')

from chat import routes  # This must stay at the bottom
