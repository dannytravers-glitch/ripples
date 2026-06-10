import os
import urllib.request
import xml.etree.ElementTree as ET
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import google.generativeai as genai

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GOOGLE_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

PREVIOUS_HEADLINES = set()

def fetch_feed_data():
    urls = [
        "https://feeds.bbci.co.uk/news/rss.xml",
        "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
        "https://feeds.skynews.com/feeds/rss/home.xml"
    ]
    
    current_entries = []
    global PREVIOUS_HEADLINES
    
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'IntelligenceSignal/1.0'})
            with urllib.request.urlopen(req, timeout=8) as response:
                root = ET.fromstring(response.read())
                for item in root.findall('.//item'):
                    title = item.find('title')
                    if title is not None and title.text:
                        current_entries.append(title.text.strip())
        except Exception:
            continue
            
    current_set = set(current_entries[:30])
    
    if not PREVIOUS_HEADLINES:
        PREVIOUS_HEADLINES = current_set
        return "BASELINE_CAPTURE", list(current_set)[:12]
        
    new_signals = list(current_set - PREVIOUS_HEADLINES)
    dropped_signals = list(PREVIOUS_HEADLINES - current_set)
    PREVIOUS_HEADLINES = current_set
    
    return "DELTA_STREAM", {"added": new_signals, "dropped": dropped_signals, "all": list(current_set)[:10]}

@app.get("/")
def read_root():
    return {"status": "online"}

@app.get("/briefing")
def get_briefing():
    try:
        mode, payload = fetch_feed_data()
        
        system_instruction = (
            "You are a high-speed data stream parsing engine. Do not write intros or paragraphs. "
            "Process the given news wire changes and output ONLY short, sharp, single-line alert streams. "
            "Format every single item on its own new line starting with a status token, "
            "like this: [NEW_SIGNAL] -> Headline or [DROPPED] -> Headline."
        )
        
        model = genai.GenerativeModel(model_name="gemini-1.5-flash", system_instruction=system_instruction)
        
        if mode == "BASELINE_CAPTURE":
            prompt = "Establish tactical baseline alert lines for these current intercepts:\n\n" + "\n".join(payload)
            response = model.generate_content(prompt)
            return {"briefing": response.text.strip()}
        else:
            prompt = (
                f"Analyze updates from this loop execution cycle.\n"
                f"NEWLY DETECTED SIGNALS:\n{os.linesep.join(payload['added'])}\n\n"
                f"DROPPED FROM STREAM:\n{os.linesep.join(payload['dropped'])}\n\n"
                f"If no new signals are present, select 2 items to run a routine refresh update: {os.linesep.join(payload['all'])}"
            )
            response = model.generate_content(prompt)
            return {"briefing": response.text.strip()}
    except Exception as e:
        return {"briefing": f"[!] Stream Exception: {str(e)}"}