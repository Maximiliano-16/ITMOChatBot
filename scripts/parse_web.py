import requests
from bs4 import BeautifulSoup
import json
import re
from urllib.parse import urljoin


def parse_sections(url, section_titles):
    """
    Парсит указанные секции (по заголовкам) с содержимым из страницы.
    Возвращает список словарей {'program_url', 'section', 'content'}.
    """
    resp = requests.get(url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')

    sections_data = []
    # Проходим по каждому заголовку
    for title in section_titles:
        # Ищем тег заголовка любого уровня, содержащий текст секции
        header = soup.find(
            lambda tag: tag.name in ['h1', 'h2', 'h3', 'h4', 'h5', 'h6']
                        and title.lower() in tag.get_text(strip=True).lower()
        )
        if not header:
            continue
        # Собираем все элементы до следующего заголовка того же уровня
        content_parts = []
        for sib in header.next_siblings:
            if sib.name == header.name:
                # достигли следующего раздела того же уровня — остановка
                break
            # добавляем текстовые блоки и списки
            if hasattr(sib, 'get_text'):
                text = sib.get_text(separator='\n', strip=True)
                if text:
                    content_parts.append(text)
        content = "\n\n".join(content_parts).strip()
        sections_data.append({
            'program_url': url,
            'section': title,
            'content': content
        })
    return sections_data


def main():
    urls = [
        "https://abit.itmo.ru/program/master/ai",
        "https://abit.itmo.ru/program/master/ai_product"
    ]
    targets = [
        "О программе",
        "Карьера",
        "Как поступить",
        "Международные возможности",
        "Часто задаваемые вопросы"
    ]

    all_sections = []
    for url in urls:
        try:
            secs = parse_sections(url, targets)
            all_sections.extend(secs)
        except Exception as e:
            print(f"Ошибка при парсинге {url}: {e}")

    # Сохраняем в JSON
    with open('../data/raw/itmo_master_sections.json', 'w', encoding='utf-8') as f:
        json.dump(all_sections, f, ensure_ascii=False, indent=2)

    print("Секции сохранены в itmo_master_sections.json")


if __name__ == "__main__":
    main()
