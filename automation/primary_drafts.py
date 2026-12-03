"""Reuse a private primary draft only; all publication assessors still run afresh."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import re
from urllib.parse import urlsplit

import jsonschema
from . import content
from .depth import ARTICLE, NeedsReview, Pipeline, digest
from .source_images import _read_regular, _safe_path


def recorded_web_open(items):
    """CLI batches encode genuine page views as ``other`` with structured results."""
    for item in items:
        if not isinstance(item, dict) or item.get('type') != 'web_search':
            continue
        action = item.get('action', {})
        if not isinstance(action, dict):
            continue
        if action.get('type') == 'open_page':
            return True
        if action.get('type') != 'other' or not isinstance(item.get('results'), list):
            continue
        for result in item['results']:
            if not isinstance(result, dict):
                continue
            url, reference, snippet = (result.get(key, '') for key in ('url', 'ref_id', 'snippet'))
            if not all(isinstance(value, str) for value in (url, reference, snippet)):
                continue
            try: parsed = urlsplit(url)
            except ValueError: continue
            if (parsed.scheme == 'https' and parsed.netloc and not re.search(r'\s', url)
                    and re.fullmatch(r'turn\d+view\d+', reference)
                    and re.fullmatch(r'\s*Total lines:\s*[1-9]\d*\s*', snippet)):
                return True
    return False


def valid_article(draft, paths):
    jsonschema.validate(draft, ARTICLE)
    rows = draft['pages']
    if len(rows) != len(paths) or {row['path'] for row in rows} != set(paths):
        raise ValueError('primary composition returned unexpected candidate paths')
    if any(not row['body'].strip() for row in rows) or not draft['sources']:
        raise ValueError('primary composition has an empty body or no external sources')
    for source in draft['sources']:
        if not source['url'].startswith('https://') or any(
                not source[key].strip() for key in ('title', 'locator', 'quote', 'supports')):
            raise ValueError('primary composition source is incomplete')


def load_primary(pipeline, payload):
    """Any absent, changed, incomplete or unsafe cache falls back to full authoring."""
    try:
        root = Path(pipeline.runner.root).resolve()
        paper = pipeline.primary_paper
        source_sha = paper['source_sha256']
        if not re.fullmatch('[0-9a-f]{64}', source_sha):
            return None
        prefix = Path('state/primary-drafts') / source_sha
        def safe(relative):
            relative = Path(relative)
            if relative.is_absolute() or '..' in relative.parts or not relative.is_relative_to(prefix):
                raise ValueError('primary artifact path escapes its source directory')
            path = root / relative
            _safe_path(root, path)
            return path
        manifest_path = safe(prefix / 'artifact.json')
        manifest_bytes = _read_regular(root, manifest_path)
        artifact = json.loads(manifest_bytes)
        target = paper['markdown_path']
        matching = [entity for entity in payload['registry']['entities']
                    if entity['id'] == paper['id']]
        if (len(matching) != 1 or matching[0].get('type') != '论文'
                or matching[0].get('markdown_path') != target
                or matching[0].get('source_sha256') != source_sha
                or target not in payload['candidates']
                or artifact['paper_id'] != paper['id'] or artifact['paper_path'] != target
                or artifact['source_pages_sha256'] != digest(payload['pages'])
                or artifact['questions_sha256'] != digest(payload['notes']['questions'])
                or artifact['index_sha256'] != digest(payload['extraction_index'])):
            return None
        stage = safe(artifact['role_stage_path'])
        output_path, log_path = safe(artifact['output_path']), safe(artifact['worker_log_path'])
        if (not stage.is_dir() or output_path != stage/'output.json'
                or log_path != stage/'worker.log'):
            return None
        output, log = _read_regular(root, output_path), _read_regular(root, log_path)
        if (hashlib.sha256(output).hexdigest() != artifact['output_sha256']
                or hashlib.sha256(log).hexdigest() != artifact['worker_log_sha256']):
            return None
        draft = json.loads(output)
        valid_article(draft, [target])
        # A private candidate name may have merged into a newer concept alias.
        # Unknown links invalidate the cache; never rewrite recorded author output.
        known = {name.casefold() for entity in payload['registry']['entities']
                 for name in [entity['canonical_name']] + entity.get('aliases', [])}
        for match in re.finditer(r'\[\[([^\n]+?)\]\]', draft['pages'][0]['body']):
            name = match[1].partition('|')[0].partition('#')[0].strip().casefold()
            if name not in known:
                return None
        events = []
        for line in log.decode('utf-8').splitlines():
            try: events.append(json.loads(line))
            except json.JSONDecodeError: pass  # CLI diagnostics may share stderr.
        completed = [event.get('item', {}) for event in events if event.get('type') == 'item.completed']
        types = {event.get('item', {}).get('type') for event in events}
        messages = [item.get('text', '') for item in completed if item.get('type') == 'agent_message']
        if (not any(event.get('type') == 'turn.completed' for event in events)
                or any(event.get('type') in {'turn.failed', 'error'} for event in events)
                or not recorded_web_open(completed)
                or types.intersection({'command_execution', 'mcp_tool_call', 'file_change'})
                or not messages or json.loads(messages[-1]) != draft):
            return None
        return draft, dict(artifact, artifact_sha256=hashlib.sha256(manifest_bytes).hexdigest())
    except (OSError, ValueError, TypeError, KeyError, AttributeError, jsonschema.ValidationError):
        return None


def compose_primary(pipeline, instruction, payload):
    cached = load_primary(pipeline, payload)
    if cached is None:
        return None
    primary, provenance = cached
    target = provenance['paper_path']
    remaining = {path: body for path, body in payload['candidates'].items() if path != target}
    result = primary
    concept_proposals = []
    if remaining:
        def author_one(path, body):
            from .new_concept_drafts import load_new_concept
            proposal = load_new_concept(pipeline, payload, path)
            if proposal is not None:
                draft, record = proposal
                directory = pipeline.job/'primary-composition'/Path(path).stem/'depth-writing'
                directory.mkdir(parents=True)
                content.dump(directory/'output.json', draft)
                content.dump(directory/'reused-new-concept.json', record)
                return draft, record
            author = Pipeline(pipeline.runner,
                pipeline.job/'primary-composition'/Path(path).stem, images=pipeline.images)
            draft = author.stage('depth-writing', ARTICLE,
                instruction + ' 仅输出本轮candidates中的这一页；primary_draft为只读论文正文，不得重写。'
                '冻结10题针对primary_draft；本页概念仍须完整解释机制及具体模块应用，旧页只作有据增量。'
                '必须重新实际查阅外部可靠来源并记录sources，不能把primary_draft或其来源记录当事实凭据。',
                dict(payload, candidates={path: body}, primary_draft=primary), web=True)
            try:
                valid_article(draft, [path])
            except (ValueError, jsonschema.ValidationError) as exc:
                raise NeedsReview(str(exc)) from exc
            return draft, None
        with ThreadPoolExecutor(max_workers=min(4, len(remaining))) as pool:
            futures = [pool.submit(author_one, path, body) for path, body in remaining.items()]
            results = [future.result() for future in futures]
            drafts = [result[0] for result in results]
            concept_proposals = [result[1] for result in results if result[1] is not None]
        result = {key: primary[key] + [row for draft in drafts for row in draft[key]]
                  for key in ('pages', 'sources', 'review')}
    valid_article(result, payload['candidates'])
    directory = pipeline.job/'depth-writing'
    directory.mkdir()
    content.dump(directory/'output.json', result)
    content.dump(directory/'composition.json', dict(provenance,
        composed_payload_sha256=digest(result),
        composed_output_sha256=hashlib.sha256((directory/'output.json').read_bytes()).hexdigest(),
        remaining_stages=['primary-composition/'+Path(path).stem+'/depth-writing' for path in remaining],
        new_concept_proposals=concept_proposals,
        remaining_stage=None if not remaining else 'See remaining_stages'))
    return result
