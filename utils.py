from models.audio import AudioStream

def save_audio_stream_to_file(audio_stream: AudioStream, output_path: str):
    with open(output_path, "wb") as f:
        for chunk in audio_stream:
            if chunk:
                f.write(chunk)