"""Full flow of a message from telegram: save -> process -> generate response
-> send response -> save response.
"""

from sqlalchemy.orm import Session
from app.core.prompts import FALLBACK_REPLY, UNSUPPORTED_MEDIA_REPLY
