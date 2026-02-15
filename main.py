import os
import cv2
import time
import threading
import queue
from vlm_client import SquatVLMClient
from fsm import SquatFSM
os.environ.pop('http_proxy', None)
os.environ.pop('https_proxy', None)
os.environ.pop('all_proxy', None)
os.environ.pop('ALL_PROXY', None)

class CloudSquatApp:
    def __init__(self):
        self.vlm_client = SquatVLMClient()
        self.fsm = SquatFSM()
        self.result_queue = queue.Queue()
        self.is_processing = False
        self.last_req_time = 0

    def ai_worker(self, frame):
        try:
            res = self.vlm_client.analyze_frame(frame)
            if res:
                self.result_queue.put(res)
        except Exception as e:
            print(f"Worker Error: {e}")
        finally:
            self.is_processing = False

    def run(self):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        while True:
            ret, frame = cap.read()
            if not ret: break

            now = time.time()
            if not self.is_processing and (now - self.last_req_time > 0.3):
                self.is_processing = True
                self.last_req_time = now
                t = threading.Thread(target=self.ai_worker, args=(frame.copy(),))
                t.daemon = True
                t.start()

            while not self.result_queue.empty():
                msg = self.result_queue.get_nowait()
                print(f"AI Result: {msg.get('state')}")
                self.fsm.update(msg)

            status = self.fsm.get_status()
            
            cv2.rectangle(frame, (0, 0), (300, 120), (30, 30, 30), -1)
            cv2.putText(frame, f"State: {status['state']}", (20, 40), 1, 1.5, (255, 255, 255), 2)
            cv2.putText(frame, f"Reps: {status['count']}", (20, 90), 1, 2, (0, 255, 0), 2)
            
            cv2.imshow('GPT-4o Squat Tracker', frame)
            if cv2.waitKey(1) & 0xFF == ord('q'): break

        cap.release()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    CloudSquatApp().run()