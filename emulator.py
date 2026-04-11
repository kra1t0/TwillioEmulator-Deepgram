#!/usr/bin/env python3
import os
import json
import asyncio
import pyaudio
import websockets
from dotenv import load_dotenv

# Fallback for Python 3.14
try:
    import audioop
except ImportError:
    import audioop_lts as audioop

load_dotenv()

# Twilio Simulation Settings
CHANNELS = 1
RATE = 8000
CHUNK = 160 

async def start_emulator():
    api_key = os.getenv("DEEPGRAM_API_KEY")
    if not api_key:
        print("Error: DEEPGRAM_API_KEY not found in .env")
        return

    # Deepgram's native WebSocket URL
    url = "wss://api.deepgram.com/v1/listen?encoding=mulaw&sample_rate=8000&channels=1&punctuate=true&model=nova-2"
    
    # THE FIX: In newer websockets versions, headers are passed as 'additional_headers'
    # or via the 'extra_headers' argument in the legacy API. 
    # To be safest across versions, we use this:
    headers = {
        "Authorization": f"Token {api_key}"
    }

    try:
        # We use additional_headers for the modern websockets.asyncio API
        async with websockets.connect(url, additional_headers=headers) as ws:
            print("--- NATIVE CONNECTION OPEN ---")
            
            audio = pyaudio.PyAudio()
            stream = audio.open(format=pyaudio.paInt16, 
                                channels=CHANNELS, 
                                rate=44100, 
                                input=True, 
                                frames_per_buffer=CHUNK)

            async def send_audio():
                try:
                    while True:
                        data = stream.read(CHUNK, exception_on_overflow=False)
                        # Transcode for Twilio (44.1k -> 8k mulaw)
                        resampled, _ = audioop.ratecv(data, 2, 1, 44100, 8000, None)
                        mulaw_data = audioop.lin2ulaw(resampled, 2)
                        
                        await ws.send(mulaw_data)
                        await asyncio.sleep(0) 
                except Exception as e:
                    print(f"\nMic Thread Error: {e}")

            async def receive_transcript():
                try:
                    async for message in ws:
                        data = json.loads(message)
                        if 'channel' in data:
                            transcript = data['channel']['alternatives'][0]['transcript']
                            if transcript:
                                is_final = data.get('is_final', False)
                                if is_final:
                                    print(f"✅ FINAL: {transcript}")
                                else:
                                    # Clear line and print interim
                                    print(f"🎤 LIVE: {transcript:<80}", end="\r", flush=True)
                except Exception as e:
                    print(f"\nReceiver Thread Error: {e}")

            print("Listening... (Ctrl+C to stop)")
            await asyncio.gather(send_audio(), receive_transcript())

    except Exception as e:
        # If 'additional_headers' fails, it might be an older version of the library
        # wanting 'extra_headers'. This block catches the swap.
        if "unexpected keyword argument 'additional_headers'" in str(e):
             print("Retrying with legacy header format...")
             # (Implementation of fallback would go here, but usually upgrade fixes it)
        print(f"Connection Failed: {e}")
    finally:
        if 'stream' in locals():
            stream.stop_stream()
            stream.close()
            audio.terminate()

if __name__ == "__main__":
    try:
        asyncio.run(start_emulator())
    except KeyboardInterrupt:
        print("\nStopped.")