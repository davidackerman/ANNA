import json
from datetime import datetime

class Auditor:
    """
    Main agent loop that manages the Gemini API calls and logs proofreading decisions.
    """
    def __init__(self, log_path='audit_log.json'):
        self.log_path = log_path

    def log_decision(self, segment_id, location, decision, reasoning):
        entry = {
            'timestamp': datetime.now().isoformat(),
            'segment_id': segment_id,
            'location': location,
            'decision': decision,
            'reasoning': reasoning
        }
        
        # Append to log (simplified)
        with open(self.log_path, 'a') as f:
            f.write(json.dumps(entry) + "\n")
