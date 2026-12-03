"""Optional proposals for strictly new, single-paper concepts; no QA cache."""
import hashlib
import json
from pathlib import Path
import re
from html.parser import HTMLParser

import jsonschema
import markdown
from . import content
from .depth import digest
from .primary_drafts import recorded_web_open, valid_article
from .source_images import _read_regular, _safe_path


class _SeeAlso(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocked=[];self.heading=None;self.active=False;self.count=0;self.names=[];self.has_h1=False
    def handle_starttag(self, tag, attrs):
        if tag=='h1':self.has_h1=True
        if tag in ('a','code','pre','script','style'):
            self.blocked.append(tag)
        if self.blocked:
            return
        if tag=='h2':
            self.active=False;self.heading=[]
    def handle_endtag(self, tag):
        if tag in ('a','code','pre','script','style') and self.blocked:
            if self.blocked[-1]==tag:self.blocked.pop()
            return
        if not self.blocked and tag=='h2' and self.heading is not None:
            if ''.join(self.heading).strip()=='参见':
                self.active=True;self.count+=1
            self.heading=None
    def handle_data(self, data):
        if self.blocked:return
        if self.heading is not None:self.heading.append(data)
        elif self.active:
            self.names.extend(match[1].partition('|')[0].partition('#')[0].strip().casefold()
                              for match in re.finditer(r'\[\[([^\n]+?)\]\]',data))


def concept_navigation(draft, registry, target_id):
    """Known body targets and 3–6 distinct, nonself registered See also targets."""
    lookup = {name.casefold(): entity['id'] for entity in registry['entities']
              for name in [entity['canonical_name']] + entity.get('aliases', [])}
    body = draft['pages'][0]['body']
    if body.lstrip().startswith('---') or '[来源请求]' in body:
        raise ValueError('concept draft is not a complete Markdown body')
    def targets(text):
        return [match[1].partition('|')[0].partition('#')[0].strip().casefold()
                for match in re.finditer(r'\[\[([^\n]+?)\]\]', text)]
    if any(name not in lookup for name in targets(body)):
        raise ValueError('unknown concept navigation target')
    from .link_reviews import _ranges
    protected=_ranges(body)+[match.span() for match in re.finditer(
        r'\\\(.+?\\\)|\\\[.+?\\\]|\$\$.+?\$\$',body,re.S)]
    headings = [match for match in re.finditer(r'^##[ \t]+参见[ \t]*$', body, re.M)
                if not any(match.start()<right and match.end()>left for left,right in protected)]
    if len(headings) != 1:
        raise ValueError('concept needs one actual See also section')
    # Match the site's rendering, excluding literal code, HTML attrs and existing links.
    from build import inline_math
    safe=re.sub(r'\[\[[^\n]+?\]\]',lambda match:match[0].replace('|','&#124;'),body)
    safe=inline_math(safe)
    safe=re.sub(r'\\\(.+?\\\)|\\\[.+?\\\]|\$\$.+?\$\$','CONCEPTMATH',safe,flags=re.S)
    rendered=markdown.markdown(safe,extensions=['tables','fenced_code','footnotes','toc','md_in_html'],
        extension_configs={'footnotes':{'BACKLINK_TEXT':'↑'},'toc':{'permalink':False}})
    parser=_SeeAlso();parser.feed(rendered)
    ids={lookup[name] for name in parser.names if name in lookup}
    if (parser.has_h1 or parser.count != 1 or target_id in ids
            or any(name not in lookup for name in parser.names) or not 3 <= len(ids) <= 6):
        raise ValueError('concept See also needs 3–6 distinct registered nonself links')


def load_new_concept(pipeline, payload, target):
    """Any old concept, history application or mismatched proposal falls back fresh."""
    if getattr(pipeline, 'feedback', None) is not None:
        return None
    try:
        root = Path(pipeline.runner.root).resolve()
        paper = pipeline.primary_paper
        source_sha = paper['source_sha256']
        if not re.fullmatch('[0-9a-f]{64}', source_sha):
            return None
        matches = [row for row in payload['registry']['entities'] if row['markdown_path'] == target]
        parents = [row for row in payload['registry']['entities'] if row['id'] == paper['id']]
        if (len(parents) != 1 or parents[0].get('type') != '论文'
                or parents[0].get('source_sha256') != source_sha
                or parents[0].get('markdown_path') != paper['markdown_path']):
            return None
        if len(matches) != 1:
            return None
        entity = matches[0]
        cid = entity['id']
        if (sum(row['id'] == cid for row in payload['registry']['entities']) != 1
                or not re.fullmatch('C[0-9a-f]{12}', cid) or target != 'concepts/'+cid+'.md'
                or entity['type'] != '概念' or entity.get('source_sha256') != source_sha
                or entity.get('appears_in_papers') != [paper['id']]
                or target not in payload['candidates']):
            return None
        # Read the real public baseline, never the producer's simulated baseline.
        baseline_path = root/'wiki/registry.json'
        baseline_bytes = _read_regular(root, baseline_path)
        baseline = json.loads(baseline_bytes)
        names = {content.norm(name) for row in baseline['entities']
                 for name in [row['canonical_name']] + row.get('aliases', [])}
        if (any(row['id'] == cid or row['markdown_path'] == target for row in baseline['entities'])
                or any(content.norm(name) in names
                       for name in [entity['canonical_name']] + entity['aliases'])):
            return None
        prefix = Path('state/new-concept-drafts')/source_sha/cid
        def safe(value):
            path = Path(value)
            if path.is_absolute() or '..' in path.parts or not path.is_relative_to(prefix):
                raise ValueError('concept proposal escapes its source directory')
            result = root/path
            _safe_path(root, result)
            return result
        manifest_bytes = _read_regular(root, safe(prefix/'artifact.json'))
        artifact = json.loads(manifest_bytes)
        expected = dict(paper_id=paper['id'], concept_id=cid, concept_path=target,
            canonical_name=entity['canonical_name'], aliases=entity['aliases'],
            concept_identity_sha256=digest(entity), source_pages_sha256=digest(payload['pages']),
            questions_sha256=digest(payload['notes']['questions']), index_sha256=digest(payload['extraction_index']))
        if any(artifact.get(key) != value for key, value in expected.items()):
            return None
        stage = safe(artifact['role_stage_path'])
        output_path, log_path = safe(artifact['output_path']), safe(artifact['worker_log_path'])
        if not stage.is_dir() or output_path != stage/'output.json' or log_path != stage/'worker.log':
            return None
        output, log = _read_regular(root, output_path), _read_regular(root, log_path)
        if (hashlib.sha256(output).hexdigest() != artifact['output_sha256']
                or hashlib.sha256(log).hexdigest() != artifact['worker_log_sha256']):
            return None
        draft = json.loads(output)
        valid_article(draft, [target])
        concept_navigation(draft, payload['registry'], cid)
        events = []
        for line in log.decode('utf-8').splitlines():
            try: events.append(json.loads(line))
            except json.JSONDecodeError: pass
        completed = [event.get('item', {}) for event in events if event.get('type') == 'item.completed']
        types = {event.get('item', {}).get('type') for event in events}
        messages = [item.get('text', '') for item in completed if item.get('type') == 'agent_message']
        if (not any(event.get('type') == 'turn.completed' for event in events)
                or any(event.get('type') in ('turn.failed','error') for event in events)
                or not recorded_web_open(completed)
                or types.intersection({'command_execution','mcp_tool_call','file_change'})
                or not messages or json.loads(messages[-1]) != draft
                or _read_regular(root, baseline_path) != baseline_bytes):
            return None
        return draft, dict(artifact, artifact_sha256=hashlib.sha256(manifest_bytes).hexdigest(),
                           scope='new_single_paper_concept_proposal_only')
    except (OSError, ValueError, TypeError, KeyError, AttributeError, jsonschema.ValidationError):
        return None
