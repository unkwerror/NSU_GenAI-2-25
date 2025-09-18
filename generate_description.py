import argparse

from meta_generator import MetaDescriptionGenerator

if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Meta-description generating utility")
    parser.add_argument("site_name", type=str, help="Site name or topic")
    parser.add_argument("-l", "--language", type=str, help="Language: ru or en")
    parser.add_argument("--keywords", nargs="+", help="List of keywords")
    args = parser.parse_args()

    generator = MetaDescriptionGenerator()
    language = args.language if args.language else generator.detect_language(args.site_name)

    description, kw_check = generator.generate_meta_description(
        args.site_name, language=language, keywords=args.keywords
    )

    if language == "ru":
        print(f"Язык: {language}")
        print(f"Meta description: {description}")
        print(f"Длина: {len(description)} символов")
        print(f"Проверка ключевых слов: {kw_check}")
    else:
        print(f"Language: {language}")
        print(f"Meta description: {description}")
        print(f"Length: {len(description)} characters")
        print(f"Keywords check: {kw_check}")
