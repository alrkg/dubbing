from pydantic import BaseModel
from typing import List
import json

class TranscriptSegment(BaseModel):
    text: str
    start: float
    duration: float

class Transcript(BaseModel):
    segments: List[TranscriptSegment]

    @classmethod
    def from_json(cls, json_str: str) -> "Transcript":
        data = json.loads(json_str)
        segments = [TranscriptSegment(**seg) for seg in data]
        return cls(segments=segments)

    def serialize(self) -> str:
        return json.dumps(
            [seg.model_dump() for seg in self.segments],
            ensure_ascii=False
        )
