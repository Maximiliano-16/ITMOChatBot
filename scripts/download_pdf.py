# import requests
# from bs4 import BeautifulSoup
# import os
# from urllib.parse import urljoin, urlparse
#
# def download_pdfs_from_page(page_url, save_dir="pdfs"):
#     """
#     Скачивает все PDF-файлы со страницы.
#     Сначала выводит найденные ссылки для отладки, затем скачивает их.
#     """
#     # Создаем папку для сохранения, если её нет
#     os.makedirs(save_dir, exist_ok=True)
#
#     print(f"Обрабатываем страницу: {page_url}")
#     resp = requests.get(page_url)
#     resp.raise_for_status()
#     soup = BeautifulSoup(resp.text, 'html.parser')
#
#     # Находим все ссылки, указывающие на PDF
#     pdf_links = []
#     for a in soup.find_all('a', href=True):
#         href = a['href']
#         if ".pdf" in href.lower():
#             full_url = urljoin(page_url, href)
#             pdf_links.append(full_url)
#
#     # Убираем дубликаты
#     pdf_links = list(dict.fromkeys(pdf_links))
#     if not pdf_links:
#         print("  PDF-файлы не найдены.")
#         return
#
#     print("  Найдено PDF-ссылок:", len(pdf_links))
#     for link in pdf_links:
#         print("   ", link)
#
#     # Скачиваем каждый PDF
#     for link in pdf_links:
#         filename = os.path.basename(urlparse(link).path)
#         if not filename.lower().endswith(".pdf"):
#             filename += ".pdf"
#         filepath = os.path.join(save_dir, filename)
#         print(f"Скачиваем {link} -> {filepath}")
#         r = requests.get(link, stream=True)
#         r.raise_for_status()
#         with open(filepath, 'wb') as f:
#             for chunk in r.iter_content(chunk_size=8192):
#                 f.write(chunk)
#     print("Загрузка PDF завершена для", page_url)
#
# def main():
#     urls = [
#         "https://abit.itmo.ru/program/master/ai",
#         "https://abit.itmo.ru/program/master/ai_product"
#     ]
#     for url in urls:
#         try:
#             download_pdfs_from_page(url)
#         except Exception as e:
#             print(f"Ошибка при обработке {url}: {e}")
#
# if __name__ == "__main__":
#     main()


from bs4 import BeautifulSoup
import requests
import os
from urllib.parse import urljoin, urlparse
import re


def download_specific_pdfs(page_url, save_dir="pdfs"):
    """
    Скачивает PDF-файлы:
    - все ссылки .pdf
    - дополнительно явные ссылки на 'Учебный план'
    с указанием текста анкоров.
    """
    os.makedirs(save_dir, exist_ok=True)
    resp = requests.get(page_url)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, 'html.parser')

    pdf_links = set()

    # 1. Все href с .pdf
    for a in soup.find_all('a', href=True):
        href = a['href']
        if ".pdf" in href.lower():
            pdf_links.add(urljoin(page_url, href))

    # 2. Явные ссылки на текст 'Учебный план'
    #    ищем по вхождению фразы
    for a in soup.find_all('a', string=re.compile(r'Учебный\s*план',
                                                  re.IGNORECASE)):
        href = a.get('href')
        if href:
            pdf_links.add(urljoin(page_url, href))

    # 3. Отладочный вывод
    if not pdf_links:
        print(f"[{page_url}] PDF-ссылки не найдены")
        return
    print(f"[{page_url}] Найдено PDF:", pdf_links)

    # 4. Скачиваем
    for link in pdf_links:
        filename = os.path.basename(urlparse(link).path) or "plan.pdf"
        filepath = os.path.join(save_dir, filename)
        print(f"Downloading {link} -> {filepath}")
        r = requests.get(link, stream=True)
        r.raise_for_status()
        with open(filepath, 'wb') as f:
            for chunk in r.iter_content(8192):
                f.write(chunk)
    print("Download complete for", page_url)


# Пример использования
for url in [
    "https://abit.itmo.ru/program/master/ai",
    "https://abit.itmo.ru/program/master/ai_product"
]:
    download_specific_pdfs(url)

