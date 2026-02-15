import time

class SquatFSM:
    def __init__(self):
        self.state = "STANDING"
        self.rep_count = 0
        self.has_hit_bottom = False
        self.current_feedback = "Ready"

    def update(self, vlm_data):
        if not vlm_data: return

        ai_state = vlm_data.get("state", "STANDING").upper()
        
        if self.state == "STANDING":
            if ai_state == "MIDDLE":
                self.state = "DESCENDING"
                self.current_feedback = "Down"
            elif ai_state == "BOTTOM":
                self.state = "BOTTOM"
                self.has_hit_bottom = True

        elif self.state == "DESCENDING":
            if ai_state == "BOTTOM":
                self.state = "BOTTOM"
                self.has_hit_bottom = True
            elif ai_state == "STANDING":
                self.state = "STANDING"

        elif self.state == "BOTTOM":
            if ai_state == "MIDDLE":
                self.state = "ASCENDING"
                self.current_feedback = "Up"
            elif ai_state == "STANDING":
                self.state = "ASCENDING"

        elif self.state == "ASCENDING":
            if ai_state == "STANDING":
                if self.has_hit_bottom:
                    self.rep_count += 1
                self.state = "STANDING"
                self.has_hit_bottom = False
            elif ai_state == "BOTTOM":
                self.state = "BOTTOM"

    def get_status(self):
        return {
            "state": self.state,
            "count": self.rep_count,
            "feedback": self.current_feedback
        }