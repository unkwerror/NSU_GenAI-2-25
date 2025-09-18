# MetaDescriptionGenerator

A class and utility for generating **meta descriptions** considering site language and keywords, using OpenAI/HuggingFace models.

---

## Contents

* [Installation](#installation)
* [Supported Models](#supported-models)
* [Class Initialization](#class-initialization)
* [Class Methods](#class-methods)

  * [`get_client`](#get_client)
  * [`detect_language`](#detect_language)
  * [`check_keywords`](#check_keywords)
  * [`_extract_description`](#_extract_description)
  * [`generate_meta_description`](#generate_meta_description)
* [Usage Examples](#usage-examples)

  * [Option 1: Using the Class](#option-1-using-the-class)
  * [Option 2: Using the CLI Script](#option-2-using-the-cli-script)
* [Example Output](#example-output)
* [Tips for Improving Generation](#tips-for-improving-generation)

---

## Installation

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Add your API token in `.env`:

```bash
HF_TOKEN=<your HuggingFace token>
# or
OPENAI_API_KEY=<your OpenAI token>
```

---

## Supported Models

The following models are supported for meta description generation:

* `meta-llama/Llama-3.2-3B-Instruct:novita`
* `moonshotai/Kimi-K2-Instruct-0905:novita`
* `Qwen/Qwen3-Next-80B-A3B-Instruct:novita`
* `openai/gpt-oss-20b:nebius`

You can specify any of these models when initializing the class:

```python
generator = MetaDescriptionGenerator(model="Qwen/Qwen3-Next-80B-A3B-Instruct:novita")
```

---

## Class Initialization

```python
from meta_generator import MetaDescriptionGenerator

generator = MetaDescriptionGenerator(
    model="openai/gpt-oss-20b:nebius",
    temperature=0.3,
    top_p=0.8
)
```

**Parameters:**

* `model` — model name used for text generation.
* `temperature` — randomness of text (lower = more stable).
* `top_p` — probability threshold for token filtering (controls diversity).

---

## Class Methods

### `get_client() -> OpenAI`

Static method to connect to the OpenAI/HuggingFace client.

**Returns:** `OpenAI` instance.

**Raises:**

* `ValueError` if neither `HF_TOKEN` nor `OPENAI_API_KEY` is found.

---

### `detect_language(text: str) -> str`

Automatically detects the language of a text.

**Parameters:**

* `text` — text to analyze.

**Returns:** `"ru"` (Russian) or `"en"` (English).

---

### `check_keywords(description: str, keywords: list[str], language: str) -> str`

Checks if all keywords are present in the description.

**Parameters:**

* `description` — meta description text.
* `keywords` — list of keywords.
* `language` — text language (`"ru"` or `"en"`).

**Returns:**
A string with the check result:

* `"all keywords are present."`
* `"missing keywords: ..."`

---

### `_extract_description(choice) -> str | None`

Internal method to extract text from the model response.

**Parameters:**

* `choice` — model response object.

**Returns:** Description string or `None`.

**Note:**
Handles different response formats (`content`, `text`, `reasoning_content`).

---

### `generate_meta_description(topic: str, language: str = None, keywords: list[str] = None, max_attempts: int = 3, min_length: int = 20) -> tuple[str, str]`

Generates a meta description considering language and keywords. Retries up to `max_attempts` if the text is too short or missing keywords.

**Parameters:**

* `topic` — website topic or name.
* `language` — `"ru"` or `"en"`. If `None`, it is auto-detected.
* `keywords` — list of keywords that must appear in the description.
* `max_attempts` — number of generation attempts (default 3).
* `min_length` — minimum description length in characters (default 20).

**Returns:** Tuple `(description, kw_check)`

* `description` — generated meta description (string).
* `kw_check` — keyword check result (string).

---

## Usage Examples

### Option 1: Using the Class

```python
from meta_generator import MetaDescriptionGenerator

generator = MetaDescriptionGenerator(temperature=0.3, top_p=0.8)

description, kw_check = generator.generate_meta_description(
    topic="surfing",
    language="en",
    keywords=["deadly", "waves"]
)

print(f"Meta description: {description}")
print(f"Keywords check: {kw_check}")
```

---

### Option 2: Using the CLI Script `generate_description.py`

```bash
python3 generate_description.py "surfing" --keywords deadly waves
```

---

## Example Output

```
Language: en
Meta description: Ride the deadly waves with expert tips, gear reviews, and thrilling surf stories. Join the community of fearless riders.
Length: 120 characters
Keywords check: all keywords are present.
```

---

## Tips for Improving Generation

1. **Temperature (`temperature`)**

   * Lower values (0.2–0.4) produce more stable and consistent text.
   * Higher values (0.6–0.8) can increase creativity but may produce unwanted outputs.

2. **Top-p (`top_p`)**

   * Lower values (0.7–0.8) reduce randomness, making keywords more likely to appear.
   * Higher values (0.9–1.0) allow more diverse phrases but may miss keywords.

3. **Retries (`max_attempts`)**

   * Use 2–5 attempts to ensure keywords appear and description is not too short.

4. **Minimum length (`min_length`)**

   * Avoid extremely short outputs that may skip key instructions.
   * Recommended: 20–50 characters depending on the topic.

5. **Keyword instructions**

   * Explicitly include instructions like `"Make sure to include the words: X, Y"` for better compliance.

6. **Language detection**

   * The auto-detection works well for Russian vs English, but specify manually if your topic is ambiguous.

---

