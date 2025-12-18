import google.generativeai as genai
from models.transcript import Transcript

# 라이브러리 전용 예외 생성 필요
class Translator:
    def __init__(self, 
        api_key: str, 
        model_name: str = "gemini-2.5-flash"
    ):
        genai.configure(api_key=api_key)
        self._model = genai.GenerativeModel(model_name=model_name)

    def _create_prompt(
        self, 
        content: str, 
        target_language: str
    ) -> str:
        return (
            f"Translate the following sentence into {target_language}.\n"
            f"{content}"
        )
    
    def translate(
        self, 
        transcript: Transcript,
        target_language: str = "korean"
    ) -> Transcript:
        try:
            prompt = self._create_prompt(
                content=transcript.serialize(), 
                target_language=target_language
            )

            response = self._model.generate_content(
                contents=prompt,
                generation_config=genai.GenerationConfig(
                    response_mime_type="application/json", 
                    response_schema=Transcript
                )
            )

            return Transcript.from_json(response.text)
        
        except Exception as e:
            raise RuntimeError(f"Translation failed for language: {target_language}") from e