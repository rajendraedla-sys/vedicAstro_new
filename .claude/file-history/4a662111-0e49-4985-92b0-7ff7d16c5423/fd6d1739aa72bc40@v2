"""
Translation Service — AI4Bharat IndicTrans2 for Indian Language Support.

Translates any English text to Telugu, Hindi, Tamil (and 19 more Indian languages).
Uses the 200M distilled model for fast CPU inference.

Usage:
    translator = get_translator()
    result = translator.translate("Saturn in 10th house gives career success", "tel_Telu")
    # → "10వ భావంలో శని వృత్తి విజయాన్ని ఇస్తుంది"
"""

import logging
from typing import List, Optional

logger = logging.getLogger(__name__)

# IndicTrans2 language codes
LANG_CODES = {
    "hi": "hin_Deva",   # Hindi
    "te": "tel_Telu",   # Telugu
    "ta": "tam_Taml",   # Tamil
    "kn": "kan_Knda",   # Kannada
    "ml": "mal_Mlym",   # Malayalam
    "bn": "ben_Beng",   # Bengali
    "mr": "mar_Deva",   # Marathi
    "gu": "guj_Gujr",   # Gujarati
    "pa": "pan_Guru",   # Punjabi
    "or": "ory_Orya",   # Odia
    "sa": "san_Deva",   # Sanskrit
    "en": "eng_Latn",   # English
}

# Reverse mapping
LANG_FROM_CODE = {v: k for k, v in LANG_CODES.items()}

_translator = None
_model_loaded = False


class LLMTranslator:
    """Uses the existing DeepSeek/OpenAI LLM to translate text to Indian languages.

    This approach works because:
    1. No extra model download needed (uses existing LLM)
    2. DeepSeek handles Hindi very well, Telugu/Tamil reasonably
    3. Preserves Jyotish terminology correctly (the LLM understands astrology context)
    4. Runs async in thread pool (non-blocking)
    """

    def __init__(self):
        self._client = None

    def _get_client(self):
        if not self._client:
            from openai_client import get_openai_client
            self._client = get_openai_client()
        return self._client

    def translate(self, text: str, target_lang: str = "te") -> str:
        if not text or not text.strip() or target_lang == "en":
            return text

        lang_names = {
            "hi": "Hindi (हिन्दी)",
            "te": "Telugu (తెలుగు)",
            "ta": "Tamil (தமிழ்)",
            "kn": "Kannada (ಕನ್ನಡ)",
            "ml": "Malayalam (മലയാളം)",
            "bn": "Bengali (বাংলা)",
            "mr": "Marathi (मराठी)",
            "gu": "Gujarati (ગુજરાતી)",
        }
        lang_name = lang_names.get(target_lang, target_lang)

        try:
            from openai_client import FAST_MODEL
            client = self._get_client()
            response = client.chat.completions.create(
                model=FAST_MODEL,
                messages=[
                    {"role": "system", "content": (
                        f"You are a professional translator. Translate the following Vedic astrology report from English to {lang_name}. "
                        f"RULES:\n"
                        f"1. Keep ALL markdown formatting (##, **, ★, ---, etc.) EXACTLY as-is\n"
                        f"2. Keep planet period headers like '[Mercury–Saturn · Jun 2025 – Feb 2028]' in English\n"
                        f"3. Keep star ratings (★★★★☆) as-is\n"
                        f"4. Keep [CURRENT], [PAST], [FUTURE] badges as-is\n"
                        f"5. Translate all descriptive/explanatory text to {lang_name}\n"
                        f"6. For Jyotish terms: use the {lang_name} equivalent if commonly used (e.g., योगकारक for yogakaraka in Hindi), otherwise keep Sanskrit/English\n"
                        f"7. Preserve all numbers, dates, and house numbers\n"
                        f"8. Output ONLY the translated text, no explanations"
                    )},
                    {"role": "user", "content": text}
                ],
                max_tokens=8000,
                temperature=0.1,
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            logger.warning(f"LLM translation failed: {e}")
            return text

    def translate_batch(self, texts: List[str], target_lang: str = "te") -> List[str]:
        return [self.translate(t, target_lang) for t in texts]

    @property
    def is_available(self) -> bool:
        try:
            from openai_client import get_openai_client
            return True
        except Exception:
            return False


def get_translator() -> LLMTranslator:
    """Get or create the singleton translator."""
    global _translator
    if _translator is None:
        _translator = LLMTranslator()
    return _translator
