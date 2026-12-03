"""Find complete, source-matched local page images for related papers."""
import hashlib
import json
import os
import re
import stat
from pathlib import Path


def _safe_path(root, path):
    try:
        relative = path.relative_to(root)
    except ValueError:
        raise ValueError('cache path is outside project root')
    current = root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError('symlink cache path rejected')
    if not path.resolve(strict=True).is_relative_to(root):
        raise ValueError('resolved cache path is outside project root')


def _read_regular(root, path):
    _safe_path(root, path)
    before = path.lstat()
    if not stat.S_ISREG(before.st_mode):
        raise ValueError('cache file is not a regular file')
    flags = os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0)
    with os.fdopen(os.open(str(path), flags), 'rb') as stream:
        opened = os.fstat(stream.fileno())
        if not stat.S_ISREG(opened.st_mode) or (opened.st_dev, opened.st_ino) != (before.st_dev, before.st_ino):
            raise ValueError('cache file changed before reading')
        data = stream.read()
        finished = os.fstat(stream.fileno())
    _safe_path(root, path)
    after = path.lstat()
    identity = lambda s: (s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns)
    if identity(before) != identity(finished) or identity(before) != identity(after):
        raise ValueError('cache file changed while reading')
    return data


def _canonical_pages(pages):
    if not isinstance(pages, list) or not pages:
        raise ValueError('source pages are empty or not a list')
    canonical = []
    for number, page in enumerate(pages, 1):
        if not isinstance(page, dict) or not isinstance(page.get('text'), str):
            raise ValueError('source pages do not have complete physical page numbers 1..N')
        physical = page.get('page') if 'page' in page else page.get('pdf_page')
        if type(physical) is not int or physical != number:
            raise ValueError('source pages do not have complete physical page numbers 1..N')
        if 'pdf_page' in page and (type(page['pdf_page']) is not int or page['pdf_page'] != physical):
            raise ValueError('page and pdf_page physical page numbers disagree')
        clean = {key: value for key, value in page.items() if key != 'pdf_page'}
        clean['page'] = physical
        canonical.append(clean)
    return canonical


def cached_related_images(root, primary_id, records):
    """Return (absolute Paths, manifest rows, {paper_id: missing reason}).

    Explicit legacy ``pdf_page`` coordinates become canonical ``page`` values;
    if both exist they must agree. All other page fields must match exactly.
    Page positions are never inferred from list order. A paper is attached completely or
    not at all; an incomplete newer cache does not hide a valid older cache.
    Manifest ``path`` and ``relative_path`` are project-relative POSIX paths.
    """
    root = Path(root).resolve()
    logs = root / 'state/logs'
    paths, manifest, missing = [], [], {}
    try:
        _safe_path(root, logs)
        if not logs.is_dir():
            raise ValueError('state/logs is not a directory')
        runs = list(logs.iterdir())
    except (OSError, ValueError) as error:
        return paths, manifest, {paper_id: 'no safe source cache: '+str(error)
                                 for paper_id in records if paper_id != primary_id}

    for paper_id, record in sorted(records.items(), key=lambda item: str(item[0])):
        if paper_id == primary_id:
            continue
        try:
            if not isinstance(record, dict):
                raise ValueError('archived source record is not an object')
            pdf_sha = record.get('sha256', '')
            if not isinstance(pdf_sha, str) or not re.fullmatch(r'[0-9a-f]{64}', pdf_sha):
                raise ValueError('archived PDF SHA-256 is missing or invalid')
            archived = record.get('pages')
            if not isinstance(archived, list) or any(not isinstance(p, dict) for p in archived):
                raise ValueError('archived pages are missing or invalid')
            expected = _canonical_pages(archived)
        except ValueError as error:
            missing[paper_id] = str(error)
            continue

        candidates, reasons = [], []
        for run in runs:
            if run.is_symlink():
                reasons.append('symlink run cache ignored')
                continue
            if not run.is_dir():
                continue
            directory = run / pdf_sha
            if not directory.exists() and not directory.is_symlink():
                continue
            source = directory / 'source.json'
            try:
                _safe_path(root, source)
                candidates.append((source.stat().st_mtime_ns, source))
            except (OSError, ValueError) as error:
                reasons.append(str(error))

        found = False
        for _, source in sorted(candidates, key=lambda entry: (entry[0], str(entry[1])), reverse=True):
            try:
                source_bytes = _read_regular(root, source)
                cached = _canonical_pages(json.loads(source_bytes))
                if cached != expected:
                    raise ValueError('cached source pages differ from archived source')
                images = source.parent / 'page-images'
                _safe_path(root, images)
                if not images.is_dir():
                    raise ValueError('page-images is not a directory')
                names = {'page-%03d.png' % number for number in range(1, len(expected)+1)}
                actual = {p.name for p in images.iterdir()
                          if p.name.startswith('page-') and p.name.endswith('.png')}
                if actual != names:
                    raise ValueError('incomplete or unexpected page-image set; expected physical pages 1..%d' % len(expected))
                paper_paths, rows = [], []
                source_sha = hashlib.sha256(source_bytes).hexdigest()
                for number in range(1, len(expected)+1):
                    image = images / ('page-%03d.png' % number)
                    image_bytes = _read_regular(root, image)
                    if (not image_bytes.startswith(b'\x89PNG\r\n\x1a\n')
                            or not image_bytes.endswith(b'\x00\x00\x00\x00IEND\xaeB`\x82')):
                        raise ValueError('invalid or incomplete PNG for physical page %d' % number)
                    relative = image.relative_to(root).as_posix()
                    rows.append(dict(paper_id=paper_id, physical_page=number,
                                     pdf_sha256=pdf_sha, image_sha256=hashlib.sha256(image_bytes).hexdigest(),
                                     path=relative, relative_path=relative, source_json_sha256=source_sha))
                    paper_paths.append(image)
                # Recheck the source after reading the full image set.
                if _read_regular(root, source) != source_bytes:
                    raise ValueError('source cache changed while inspecting its images')
                paths.extend(paper_paths)
                manifest.extend(rows)
                found = True
                break
            except (OSError, ValueError, TypeError) as error:
                reasons.append(source.relative_to(root).as_posix()+': '+str(error))
        if not found:
            missing[paper_id] = 'no complete source-matched image cache: '+('; '.join(reasons[-4:]) or 'no content-addressed source.json found')
    return paths, manifest, missing


def cached_detail_images(root, paper):
    """Verify optional PDF detail clips and return paths plus redacted descriptors.

    Only the fixed content-addressed primary-draft manifest is considered. A
    malformed member rejects the entire set; absence is not an error. The caller
    assigns attachment indices after its complete primary/related page images.
    """
    import math
    root = Path(root).resolve()
    paper_id = paper.get('id', '')
    pdf_sha = paper.get('source_sha256', '')
    if not isinstance(pdf_sha, str) or not re.fullmatch('[0-9a-f]{64}', pdf_sha):
        return [], [], {paper_id: 'detail cache has no valid source SHA-256'}
    base = Path('state/primary-drafts') / pdf_sha
    manifest_path = root / base / 'page-detail-manifest.json'
    if not manifest_path.exists() and not manifest_path.is_symlink():
        return [], [], {}
    phase = 'manifest'
    try:
        manifest_bytes = _read_regular(root, manifest_path)
        rows = json.loads(manifest_bytes)
        if not isinstance(rows, list) or len(rows) > 12:
            raise ValueError('invalid detail count')
        if not rows:
            return [], [], {}
        import fitz
        def relative_path(value, prefix=None):
            if not isinstance(value, str):
                raise ValueError('non-string path')
            relative = Path(value)
            if relative.is_absolute() or '..' in relative.parts or not relative.parts:
                raise ValueError('unsafe relative path')
            if prefix is not None and not relative.is_relative_to(prefix):
                raise ValueError('detail path escapes source cache')
            return root / relative
        phase = 'source PDF'
        pdf_path = relative_path(rows[0]['source_pdf_path'])
        pdf_bytes = _read_regular(root, pdf_path)
        if hashlib.sha256(pdf_bytes).hexdigest() != pdf_sha:
            raise ValueError('source PDF hash mismatch')
        paths, descriptors, seen = [], [], set()
        pixels = 0
        with fitz.open(stream=pdf_bytes, filetype='pdf') as pdf:
            if pdf.is_encrypted:
                raise ValueError('encrypted source PDF')
            for row in rows:
                phase = 'source identity'
                if (row['source_pdf_path'] != rows[0]['source_pdf_path']
                        or row['source_pdf_sha256'] != pdf_sha
                        or row.get('pdf_sha256', pdf_sha) != pdf_sha):
                    raise ValueError('mixed source PDFs')
                phase = 'geometry'
                page, region = row['physical_page'], row['region']
                if (type(page) is not int or not 1 <= page <= len(pdf)
                        or not isinstance(region, str) or not region.strip() or len(region) > 160):
                    raise ValueError('invalid detail locator')
                matrix, bounds, alpha = row['render_matrix'], row['pdf_clip_points'], row['alpha']
                finite = lambda value: type(value) in (int, float) and math.isfinite(value)
                if (not isinstance(matrix, list) or len(matrix) != 2
                        or any(not finite(x) or not 0 < x <= 4 for x in matrix)
                        or not isinstance(bounds, list) or len(bounds) != 4
                        or any(not finite(x) for x in bounds) or type(alpha) is not bool):
                    raise ValueError('invalid rendering parameters')
                rectangle = pdf[page-1].rect
                if not (rectangle.x0 <= bounds[0] < bounds[2] <= rectangle.x1
                        and rectangle.y0 <= bounds[1] < bounds[3] <= rectangle.y1):
                    raise ValueError('clip outside physical page')
                clip = fitz.Rect(bounds)
                width, height = clip.width * matrix[0], clip.height * matrix[1]
                pixels += math.ceil(width+1) * math.ceil(height+1)
                if max(width, height) > 4096 or pixels > 24000000:
                    raise ValueError('detail rendering exceeds limits')
                phase = 'image bytes'
                path = relative_path(row['path'], base)
                if path in seen:
                    raise ValueError('duplicate detail image')
                seen.add(path)
                image_bytes = _read_regular(root, path)
                image_sha = hashlib.sha256(image_bytes).hexdigest()
                if (image_sha != row['sha256'] or row.get('image_sha256', image_sha) != image_sha
                        or row.get('relative_path', row['path']) != row['path']
                        or not image_bytes.startswith(b'\x89PNG\r\n\x1a\n')
                        or not image_bytes.endswith(b'\x00\x00\x00\x00IEND\xaeB`\x82')):
                    raise ValueError('invalid detail PNG')
                phase = 'PDF rendering'
                rendered = pdf[page-1].get_pixmap(matrix=fitz.Matrix(*matrix), clip=clip,
                                                 alpha=alpha).tobytes('png')
                if rendered != image_bytes:
                    raise ValueError('detail image does not reproduce the source PDF')
                paths.append(path)
                descriptors.append(dict(paper_id=paper_id, physical_page=page, region=region,
                                        clip=list(bounds), image_sha256=image_sha))
        phase = 'stable source'
        if (_read_regular(root, manifest_path) != manifest_bytes
                or _read_regular(root, pdf_path) != pdf_bytes):
            raise ValueError('detail source changed during verification')
        return paths, descriptors, {}
    except (OSError, ValueError, TypeError, KeyError, AttributeError, IndexError, RuntimeError):
        # Exceptions may contain local paths; never put those into role payloads.
        return [], [], {paper_id: 'detail image cache failed '+phase+' verification'}
