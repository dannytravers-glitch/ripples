import tkinter as tk
from tkinter import scrolledtext
import threading
import urllib.request
import json
from datetime import datetime

class LiveIntelligenceConsole:
    def __init__(self, root):
        self.root = root
        self.root.title("LIVE SIGNALS INTELLIGENCE MONITOR")
        self.root.geometry("900x650")
        self.root.configure(bg="black")
        
        # TODO: Replace this URL with your new Render Web Service URL once deployed!
        self.backend_url = "https://symmetrical-waddle-id0q.onrender.com/briefing"
        
        # --- Top Status Panel ---
        self.status_frame = tk.Frame(root, bg="black", bd=1, relief=tk.RIDGE)
        self.status_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.status_label = tk.Label(
            self.status_frame, 
            text="CORE PIPELINE: ACTIVE // VECTOR TRACKING LOADED", 
            font=("Courier", 11, "bold"), fg="#00FF00", bg="black"
        )
        self.status_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        self.timestamp_label = tk.Label(
            self.status_frame, text="STREAM TIME: INITIALIZING", 
            font=("Courier", 11), fg="#00BB00", bg="black"
        )
        self.timestamp_label.pack(side=tk.RIGHT, padx=10, pady=5)
        
        # --- Rolling Terminal Window ---
        self.terminal_box = scrolledtext.ScrolledText(
            root, font=("Courier", 11), bg="black", fg="#00FF00",
            insertbackground="#00FF00", wrap=tk.WORD, bd=1, relief=tk.SOLID
        )
        self.terminal_box.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        # Initial greeting set to normal state
        self.terminal_box.insert(tk.END, f"[{datetime.now().strftime('%H:%M:%S')}] [SYSTEM_INIT] -> Listening on global cloud node...\n")
        self.terminal_box.config(state=tk.DISABLED)
        
        # --- Action Trigger Button ---
        self.action_btn = tk.Button(
            root, text="POLL STREAM MATRICES", 
            font=("Courier", 12, "bold"), bg="#002200", fg="#00FF00", 
            activebackground="#00FF00", activeforeground="black",
            bd=1, relief=tk.RAISED, command=self.trigger_fetch_thread
        )
        self.action_btn.pack(fill=tk.X, padx=15, pady=15, ipady=10)

    def inject_stream_update(self, raw_lines):
        """Prepends incoming signals to the top of the logging feed without wiping the screen."""
        self.terminal_box.config(state=tk.NORMAL)
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        clean_lines = raw_lines.replace("**", "").replace("###", "").strip().split("\n")
        
        header_marker = f"\n--- STREAM INTERCEPT CYCLE: {timestamp} ---\n"
        self.terminal_box.insert(1.0, header_marker)
        
        for line in reversed(clean_lines):
            if line.strip():
                self.terminal_box.insert(1.0, f"[{timestamp}] {line}\n")
                
        self.terminal_box.config(state=tk.DISABLED)

    def trigger_fetch_thread(self):
        self.action_btn.config(state=tk.DISABLED, text="SIPHONING NEW DATA CORRIDORS...", bg="#111111", fg="#666666")
        self.status_label.config(text="PIPELINE STATUS: PARSING DELTAS...", fg="#FFFF00")
        
        networking_thread = threading.Thread(target=self.fetch_intelligence_payload)
        networking_thread.daemon = True
        networking_thread.start()

    def fetch_intelligence_payload(self):
        try:
            req = urllib.request.Request(self.backend_url, headers={'User-Agent': 'Mozilla/5.0 PCClient/1.0'})
            with urllib.request.urlopen(req, timeout=120) as response:
                data = json.loads(response.read().decode('utf-8'))
                briefing_output = data.get("briefing", "No delta adjustments reported.")
                
                self.root.after(0, self.update_ui_success, briefing_output)
        except Exception as e:
            error_message = f"[ERROR] -> Stream Connection Aborted: {str(e)}"
            self.root.after(0, self.update_ui_failure, error_message)

    def update_ui_success(self, intel_report):
        self.inject_stream_update(intel_report)
        self.status_label.config(text="CORE PIPELINE: ACTIVE // WAVE TRACKING LIVE", fg="#00FF00")
        self.action_btn.config(state=tk.NORMAL, text="POLL STREAM MATRICES", bg="#002200", fg="#00FF00")
        self.timestamp_label.config(text=f"LAST INTERCEPT: {datetime.now().strftime('%H:%M:%S')}")

    def update_ui_failure(self, error_report):
        self.inject_stream_update(error_report)
        self.status_label.config(text="CORE PIPELINE: ANOMALY DETECTED", fg="#FF0000")
        self.action_btn.config(state=tk.NORMAL, text="POLL STREAM MATRICES", bg="#002200", fg="#00FF00")

if __name__ == "__main__":
    app_window = tk.Tk()
    console_engine = LiveIntelligenceConsole(app_window)
    app_window.mainloop()