from youtube_transcript_api import YouTubeTranscriptApi
from models.transcript import TranscriptSegment, Transcript
from typing import Iterable

class TranscriptFetcher:
    def __init__(self):
        self._client = YouTubeTranscriptApi()

    def fetch_transcript(
        self, 
        video_id: str, 
        languages: Iterable[str] = ("en",)
    ) -> Transcript:
        try:
            raw_data = (
                self._client
                .fetch(video_id=video_id, languages=languages)
                .to_raw_data()
            )

            segments = [
                TranscriptSegment(
                    text=seg["text"],
                    start=seg["start"],
                    duration=seg["duration"]
                )
                for seg in raw_data
            ]

            return Transcript(segments=segments)
        
        except Exception as e:
            raise RuntimeError(f"Failed to fetch transcript for video_id: {video_id}") from e