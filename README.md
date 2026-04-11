# Voice AI Emulator (Twilio + Deepgram)

This project emulates a **Twilio Media Stream** using a local microphone. It captures audio, transcodes it to the telecommunications standard (**μ-law, 8000Hz**), and streams it to **Deepgram** for real-time, low-latency transcription.

## Architecture

1. **Capture:** Raw audio via PyAudio.
2. **Transcode:** Convert PCM to μ-law (G.711) to simulate phone line quality.
3. **Stream:** Send base64-encoded chunks over a WebSocket to Deepgram.
4. **Process:** Real-time text output for AI task handling.

## Setup Instructions

1. **Install PortAudio** (Required for PyAudio):
   - **Linux (Ubuntu/Debian):** `sudo apt-get install libasound-dev portaudio19-dev`
   - **Mac:** `brew install portaudio`

2. **Install Dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Environment Variables:**
   Create a `.env` file in the root directory:

   ```text
   DEEPGRAM_API_KEY=your_actual_api_key_here
   ```

4. **Run the Emulator:**
   ```bash
   python3 emulator.py
   ```

## Usage

Once the script is running, speak into your microphone. The console will print "interim" results as you speak and "final" sentences once you pause. This allows you to test the latency and accuracy of the Canadian company's voice AI before deploying to Twilio.

## IMPORTANT
Note that the code is not complete still, There's an issue with my laptop microphone - hardware specific. Need to get that to work.. 
