"""Remove only byte-identical duplicated PDF diagnostics from role inputs."""
import hashlib


def compact_source_payload(payload):
    result = dict(payload)
    removed = []

    def pages_view(pages, location):
        if not isinstance(pages, list):
            return pages
        view = []
        for index, page in enumerate(pages):
            if not isinstance(page, dict) or not isinstance(page.get('text'), str):
                view.append(page)
                continue
            item = dict(page)
            text = page['text']
            for key in ('pdf_text', 'ocr_text'):
                value = page.get(key)
                if isinstance(value, str) and value and value in text:
                    start = text.index(value)
                    removed.append({'location': location, 'index': index, 'page': page.get('page', page.get('pdf_page')),
                        'field': key, 'sha256': hashlib.sha256(value.encode()).hexdigest(),
                        'duplicate_of_text_range': [start, start+len(value)]})
                    del item[key]
            view.append(item)
        return view

    for key in ('pages', 'source_pages'):
        if key in result:
            result[key] = pages_view(result[key], key)
    related = result.get('related_original_papers')
    if isinstance(related, dict):
        result['related_original_papers'] = {pid: pages_view(pages, 'related_original_papers/'+pid)
                                            for pid, pages in related.items()}
    return result, {'policy': 'full physical-page text unchanged; only exact repeated PDF/OCR fields removed',
                    'removed_duplicate_fields': removed}
