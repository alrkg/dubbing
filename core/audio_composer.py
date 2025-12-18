from models.transcript import Transcript
from typing import List
import os
import subprocess
import uuid

class AudioComposer:
    def synchronize_audio(
        self,
        transcript: Transcript,
        audio_paths: List[str],
        output_dir: str
    ) -> List[str]:
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        if len(transcript.segments) != len(audio_paths):
            raise ValueError("Segment count must match audio file count.")
        
        synced_audio_paths: List[str] = []

        for i, (seg, input_path) in enumerate(zip(transcript.segments, audio_paths)):
            actual_duration = self._get_audio_duration(input_path)

            # speed_ratio = (actual_duration) / (target_duration)
            # seg.duration이 0일 경우 예외처리 필요함!!!
            speed_ratio = actual_duration / seg.duration

            output_path = os.path.join(output_dir, f"synced_segment_{i:03d}.mp3")

            self._stretch_audio(
                input_path=input_path,
                output_path=output_path,
                speed=speed_ratio
            )

            synced_audio_paths.append(output_path)

        return synced_audio_paths
    
    def compose_audio(
        self,
        transcript: Transcript,
        audio_paths: List[str],
        output_path: str
    ):
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        synced_audio_paths = self.synchronize_audio(
            transcript=transcript, 
            audio_paths=audio_paths, 
            output_dir=output_dir
        )

        
        
    
    @staticmethod
    def _get_audio_duration(
        audio_path: str
    ) -> float:
        cmd = [
            "ffprobe",
            "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            audio_path
        ]

        result = subprocess.run(
            cmd,
            check=True,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL
        )

        return float(result.stdout.strip())
    
    @staticmethod
    def _stretch_audio( 
        audio_path: str,
        output_path: str,
        speed: float,
    ) -> None:
        cmd = [
            "ffmpeg",
            "-y",
            "-i", audio_path,
            "-filter:a", f"atempo={speed}",
            output_path
        ]

        subprocess.run(
            cmd,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

    @staticmethod
    def _create_concat_list(
        audio_paths: List[str], 
        output_path: str
    ) -> None:
        with open(output_path, "w", encoding="utf-8") as f:
            for path in audio_paths:
                f.write(f"file '{path}'\n")
    
    @staticmethod
    def _concatenate_audio(
        audio_paths: List[str],
        output_path: str
    ) -> str:
        
        output_dir = os.path.dirname(output_path)
        if output_dir:
            os.makedirs(output_dir, exist_ok=True)

        unique_id = uuid.uuid4().hex
        concat_list_path = os.path.join(output_dir, f"concat_list_{unique_id}.txt")  # 변수명 수정 필요\

        AudioComposer._create_concat_list(audio_paths, concat_list_path)

        cmd = [
            "ffmpeg",
            "-y", "-f", "concat", "-safe", "0",
            "-i", concat_list_path,
            "-c", "copy", output_path
        ]

        subprocess.run(
            cmd,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

        if os.path.exists(concat_list_path):
            os.remove(concat_list_path)

        return output_path
    
    @staticmethod
    # 나중엔 빈소리가 아닌 원래 영상 소리를 넣어햐 함
    def _generate_silence_audio_stream(
        duration: float,
        output_path: str
    ) -> None:
        # duration이 0보다 작을 경우 예외 처리 필요

        cmd = [
            "ffmpeg", "-y",
            "-f", "lavfi", "-i", "anullsrc=44100:cl=stero",
            "-t", str(duration),
            output_path
        ]

        subprocess.run(
            cmd,
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )