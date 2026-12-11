#!/usr/bin/env python3
"""Build and validate the portable ChatGPT skill plugin; no third-party dependencies."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


REPO = Path(__file__).resolve().parents[1]
CONFIG = REPO / 'chatgpt' / 'plugin'
PREFIX = 'skills/ppt-architect/'
MANIFEST_SCHEMA = 'https://agent-plugins.org/schemas/1.0.0/plugin.schema.json'
SUPPORTING_FILES = {
    'assets/template.html': 'assets/template.html',
    'references/route_new_deck.md': 'references/route_new_deck.md',
    'references/route_rewrite.md': 'references/route_rewrite.md',
    'references/visual_and_charts.md': 'references/visual_and_charts.md',
    'references/chatgpt-gpt-instructions.md': 'chatgpt/GPT_INSTRUCTIONS.md',
    'references/chatgpt-custom-instructions.md': 'CHATGPT_INSTRUCTIONS.md',
    'scripts/inspect_pptx.py': 'scripts/inspect_pptx.py',
    'scripts/qa_check_pptx.py': 'scripts/qa_check_pptx.py',
    'scripts/render_preview.py': 'scripts/render_preview.py',
}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def source_bytes(relative):
    path = REPO / relative
    require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(REPO),
            f'Missing or unsafe source file: {relative}')
    content = path.read_bytes().decode('utf-8')
    # The allowlisted sources are text. Normalize line endings for reproducible archives.
    return content.replace('\r\n', '\n').encode('utf-8')


def skill_bytes():
    raw = source_bytes('SKILL.md').decode('utf-8')
    require(raw.startswith('---\n'), 'Root SKILL.md needs YAML frontmatter')
    front, body = raw[4:].split('\n---\n', 1)
    # The upstream frontmatter currently uses exactly two plain scalar keys.
    # Fail explicitly if its format changes rather than silently dropping metadata.
    metadata = dict(line.split(': ', 1) for line in front.splitlines())
    require(set(metadata) == {'name', 'description'} and metadata['name'] == 'ppt-architect',
            'Unexpected root SKILL.md frontmatter')
    metadata['description'] = metadata['description'].replace(
        '（兼容 Google Antigravity 与 OpenAI Codex CLI）', '（ChatGPT 私有插件适配）')
    header = ''.join(f'{k}: {json.dumps(v, ensure_ascii=False)}\n' for k, v in metadata.items())
    heading, rest = body.lstrip('\n').split('\n', 1)
    adaptation = source_bytes('chatgpt/plugin/runtime-adapter.md').decode('utf-8').strip()
    return ('---\n' + header + '---\n\n' + heading + '\n\n' + adaptation +
            '\n\n---\n\n' + rest.lstrip('\n')).encode('utf-8')


def validate(archive, expected):
    with ZipFile(archive) as z:
        require(z.testzip() is None, 'Corrupt archive')
        require(len(z.namelist()) == len(expected) and set(z.namelist()) == set(expected),
                'Unexpected, duplicate or missing archive files')
        for item in z.infolist():
            path = PurePosixPath(item.filename)
            require(not path.is_absolute() and '..' not in path.parts and '\\' not in item.filename,
                    'Unsafe archive path')
            require(z.read(item.filename) == expected[item.filename], f'Unexpected file bytes: {path}')
        manifest = json.loads(z.read('plugin.json'))
        require(manifest['$schema'] == MANIFEST_SCHEMA and manifest['name'] == 'ppt-architect',
                'Invalid portable manifest identity')
        require(re.fullmatch(r'[0-9]+\.[0-9]+\.[0-9]+', manifest['version']), 'Invalid version')
        require(not set(manifest) & {'skills', 'mcpServers', 'apps', 'interface'}, 'Nonportable keys')
        interface = manifest['extensions']['com.openai']['interface']
        require(0 < len(interface['shortDescription']) <= 30, 'Subtitle too long')
        require(interface['category'] == 'Productivity', 'Unexpected category')
        require('apps' not in manifest['extensions']['com.openai'], 'Unexpected app binding')
        skill = z.read(PREFIX + 'SKILL.md')
        require(skill.startswith(b'---\n') and len(skill) <= 1024 * 1024, 'Invalid skill size/header')
        # JSON-quoted scalars are a valid YAML subset. Parse the exact two-key mapping.
        frontmatter = {}
        for line in skill.decode('utf-8').split('\n---\n', 1)[0][4:].splitlines():
            key, value = line.split(': ', 1)
            require(key in {'name', 'description'} and key not in frontmatter, 'Bad frontmatter key')
            frontmatter[key] = json.loads(value)
        require(frontmatter['name'] == 'ppt-architect' and isinstance(frontmatter['description'], str)
                and frontmatter['description'].strip(), 'Invalid skill metadata')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=REPO / 'dist' / 'ppt-architect-chatgpt.zip')
    parser.add_argument('--check', action='store_true', help='Validate an existing ZIP against current sources')
    args = parser.parse_args()
    entries = {'plugin.json': source_bytes('chatgpt/plugin/plugin.json'), PREFIX + 'SKILL.md': skill_bytes()}
    entries.update({PREFIX + name: source_bytes(path) for name, path in SUPPORTING_FILES.items()})
    if not args.check:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with ZipFile(args.output, 'w') as z:
            for name, data in sorted(entries.items()):
                info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
                info.compress_type = ZIP_DEFLATED
                info.external_attr = 0o100644 << 16
                z.writestr(info, data)
    validate(args.output, entries)
    print(f'Validated {args.output} ({len(entries)} files)')
    print('SHA256:', hashlib.sha256(args.output.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
