import os
import re
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()


class MetaDescriptionGenerator:
    def __init__(self, model: str = "openai/gpt-oss-20b:nebius",
                 temperature: float = 0.7,
                 top_p: float = 0.9):
        self.client = self.get_client()
        self.model = model
        self.temperature = temperature
        self.top_p = top_p

    @staticmethod
    def get_client():
        """подключение к клиенту"""

        if os.getenv("HF_TOKEN"):
            return OpenAI(
                base_url="https://router.huggingface.co/v1",
                api_key=os.environ["HF_TOKEN"],
            )
        elif os.getenv("OPENAI_API_KEY"):
            return OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        else:
            raise ValueError("HF_TOKEN or OPENAI_API_KEY not found")

    @staticmethod
    def detect_language(text: str) -> str:
        """автоматическое определение языка"""

        cyrillic_count = sum("а" <= ch.lower() <= "я" or ch == "ё" for ch in text)
        latin_count = sum("a" <= ch.lower() <= "z" for ch in text)

        if cyrillic_count > latin_count:
            return "ru"
        elif latin_count > cyrillic_count:
            return "en"
        else:
            return "ru"

    @staticmethod
    def check_keywords(description: str, keywords: list[str], language: str) -> str:
        """Проверяет наличие ключевых слов, если чего-то нет, возвращает список отсутствующих"""

        if not keywords:
            return "Ключевые слова не заданы." if language == "ru" else "No keywords provided."

        missing = [kw for kw in keywords if kw.lower() not in description.lower()]
        if missing:
            return (f"отсутствуют ключевые слова: {', '.join(missing)}"
                    if language == "ru" else
                    f"missing keywords: {', '.join(missing)}")
        else:
            return "все ключевые слова присутствуют." if language == "ru" else "all keywords are present."

    def _extract_description(self, choice):
        """
        Извлекаем текст из ответа (content или reasoning_content)
        Нужно для корректного отображения ответов от разных моделей
        """
        description = getattr(choice.message, "content", None)

        # HF router иногда кладёт в .text
        if not description:
            description = getattr(choice, "text", None)

        # OSS Nebius: всё уходит в reasoning_content
        if not description and hasattr(choice.message, "reasoning_content"):
            rc = choice.message.reasoning_content.strip()

            # пробуем достать финальный ответ в кавычках
            quotes = re.findall(r'"([^"]+)"', rc)
            if quotes:
                description = quotes[-1]  # берём последний вариант
            else:
                description = rc  # fallback — весь reasoning_content

        return description.strip() if description else None

    def generate_meta_description(self, topic: str,
                                language: str = None,
                                keywords: list[str] = None,
                                max_attempts: int = 3,
                                min_length: int = 20) -> tuple[str, str]:
        """Генерация meta description с учётом языка, ключевых слов и проверки длины"""

        if not language:
            language = self.detect_language(topic)

        # Подготовка инструкции по ключевым словам
        if keywords:
            kw_text = ", ".join(keywords)
            kw_instruction = (
                f" Включи обязательно слова: {kw_text}. Они должны быть в описании."
                if language == "ru"
                else f"Make sure to include the words: {kw_text}. They must appear in the description."
            )
        else:
            kw_instruction = ""

        language_instructions = {
            "ru": {
                "system_message": "Вы опытный маркетолог. Отвечайте ТОЛЬКО готовым meta description на русском языке, длиной не более 150 символов. Никаких объяснений, рассуждений или примеров — только само описание.",
                "prompt": f"Напиши meta description для сайта о {topic}.{kw_instruction}"
            },
            "en": {
                "system_message": "You are an experienced marketing specialist. Respond ONLY with a meta description in English, no longer than 150 characters. No explanations, no reasoning, no examples — only the description itself.",
                "prompt": f"Write a meta description for a website about {topic}.{kw_instruction}"
            }
        }

        instructions = language_instructions.get(language, language_instructions["ru"])

        for attempt in range(max_attempts):
            try:
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": instructions["system_message"]},
                        {"role": "user", "content": instructions["prompt"]}
                    ],
                    max_tokens=120,
                    temperature=self.temperature,   
                    top_p=self.top_p
                )

                choice = completion.choices[0]
                description = self._extract_description(choice)

                if not description or len(description.strip()) < min_length:
                    continue  # пробуем снова, если слишком коротко или пусто

                if len(description) > 150:
                    description = description[:147] + "..."

                # проверка ключевых слов
                kw_check = self.check_keywords(description, keywords, language) if keywords else (
                    "—" if language == "ru" else "—"
                )

                # если все ключевые слова есть, возвращаем результат
                if "missing keywords" not in kw_check and "отсутствуют ключевые слова" not in kw_check:
                    return description, kw_check

            except Exception as e:
                # если ошибка на последней попытке — возвращаем сообщение об ошибке
                if attempt == max_attempts - 1:
                    return (f"Ошибка при генерации описания: {str(e)}" if language == "ru"
                            else f"Error generating description: {str(e)}"), "—"
                continue  # иначе пробуем снова

        # если все попытки неудачны, возвращаем последний результат
        return description or "—", kw_check or "—"

