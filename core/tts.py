from elevenlabs.client import ElevenLabs
from models.transcript import TranscriptSegment, Transcript
from models.audio import AudioStream
import utils
from typing import Optional, List
import os

# 라이브러리 전용 예외 생성 필요
class TTS:
    MALE_VOICE_ID = "ZJCNdZEjYwkOElxugmW2"
    FEMALE_VOICE_ID = "uyVNoMrnUku1dZyVEXwD"

    def __init__(
        self, 
        api_key: str,
        voice_id: str = MALE_VOICE_ID,
        model_id: str = "eleven_flash_v2_5",
        output_format: str = "mp3_44100_128"
    ):
        self._client = ElevenLabs(api_key=api_key)
        self._voice_id = voice_id
        self._model_id = model_id
        self._output_format = output_format

    # 예외처리 필요
    def _generate_audio_stream(
        self,
        text: str,
        *,
        language_code: str = "ko",
        prev_text: Optional[str] = None,
        next_text: Optional[str] = None
    ) -> AudioStream:
        audio_stream = self._client.text_to_speech.convert(
            model_id=self._model_id,
            voice_id=self._voice_id,
            text=text,
            language_code=language_code,
            previous_text=prev_text,
            next_text=next_text,
            output_format=self._output_format
        )

        return audio_stream

    # 예외처리 필요
    def generate_segment_audio_stream(
        self,
        segment: TranscriptSegment,
        *,
        language_code: str = "ko",
        prev_segment: Optional[TranscriptSegment] = None,
        next_segment: Optional[TranscriptSegment] = None
    ) -> AudioStream:
        prev_text = prev_segment.text if prev_segment else None
        next_text = next_segment.text if next_segment else None

        audio_stream = self._generate_audio_stream(
            text=segment.text,
            language_code=language_code,
            prev_text=prev_text,
            next_text=next_text
        )

        return audio_stream
    
    # 예외처리 필요
    def process_transcript(
        self,
        transcript: Transcript,
        output_dir: str,
        *,
        language_code: str = "ko"
    ) -> List[str]:        
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        audio_paths: List[str] = []
        segments = transcript.segments

        for i, seg in enumerate(segments):
            prev_segment = segments[i-1] if i > 0 else None
            next_segment = segments[i+1] if i < len(segments) - 1 else None

            audio_stream = self.generate_segment_audio_stream(
                segment=seg,
                language_code=language_code,
                prev_segment=prev_segment,
                next_segment=next_segment
            )

            output_path = os.path.join(output_dir, f"segment_{i:03d}.mp3")
            utils.save_audio_stream_to_file(audio_stream=audio_stream, output_path=output_path)
            
            audio_paths.append(output_path)

        return audio_paths