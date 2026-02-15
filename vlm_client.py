import os
import cv2
import base64
from openai import OpenAI

class SquatVLMClient:
    def __init__(self):
        # Ensure your OPENAI_API_KEY is set in your environment
        self.api_key = os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OPENAI_API_KEY is missing. Please export it in your terminal.")
            
        self.client = OpenAI(api_key=self.api_key)
        self.model_name = "gpt-4o-mini" 
        
        # REVISED PROMPT: Broadened BOTTOM definition for limited range of motion
        self.prompt = """
        You are a fitness tracker for a user with LIMITED RANGE OF MOTION in a tight space.
        Observe the person's squat very carefully:
        
        1. STANDING: The person is at their absolute highest vertical position, legs straight.
        2. BOTTOM: The person is at their absolute LOWEST point of the current movement. 
           - DO NOT wait for a deep squat. 
           - As long as the hips have stopped descending and are about to rise, classify as BOTTOM.
           - Even a partial bend is BOTTOM if it's the peak of their downward phase.
        3. MIDDLE: Clearly moving between the highest and lowest points.
        
        Return ONLY one word: STANDING, MIDDLE, or BOTTOM.
        """

    def analyze_frame(self, frame):
        # 320x240 is perfect for gpt-4o-mini to see joint angles clearly
        resized_frame = cv2.resize(frame, (320, 240))
        _, buffer = cv2.imencode('.jpg', resized_frame, [int(cv2.IMWRITE_JPEG_QUALITY), 60])
        base64_image = base64.b64encode(buffer).decode('utf-8')

        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "text", "text": self.prompt},
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/jpeg;base64,{base64_image}",
                                    "detail": "low"
                                }
                            },
                        ],
                    }
                ],
                max_tokens=10,
                temperature=0.0
            )
            
            ans = response.choices[0].message.content.upper().strip()
            
            # Flexible keyword matching
            if "BOTTOM" in ans or "SQUAT" in ans: 
                return {"state": "BOTTOM"}
            if "MIDDLE" in ans or "TRANSITION" in ans: 
                return {"state": "MIDDLE"}
            
            return {"state": "STANDING"}

        except Exception as e:
            print(f"API Error: {e}")
            return None