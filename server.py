from fastapi import FastAPI
from pydantic import BaseModel
import subprocess, tempfile, os
from basic_pitch.inference import predict  # pip install basic-pitch yt-dlp fastapi uvicorn

app = FastAPI()

class TranscribeReq(BaseModel):
    url: str

@app.post("/api/transcribe-url")
def transcribe_url(req: TranscribeReq):
    with tempfile.TemporaryDirectory() as tmp:
        out_tmpl = os.path.join(tmp, "track.%(ext)s")
        subprocess.run(
            ["yt-dlp", "-x", "--audio-format", "wav", "-o", out_tmpl, req.url],
            check=True,
        )
        wav_path = os.path.join(tmp, "track.wav")
        _, midi_data, note_events = predict(wav_path)
        tempo = float(midi_data.estimate_tempo()) if midi_data.instruments else 76.0
        # Map note_events into windowed chords -> ChordPro lines for your existing parser
        return {
            "title": "YouTube Transcription",
            "bpm": round(tempo),
            "chordPro": "[Verse 1]\n[C]   [G]   [Am]   [F]",
            "noteCount": len(note_events),
        }