# -*- coding: utf-8 -*-
"""Generate localized README/CHANGELOG markdown from the JSON sources.

Source of truth:
    .readme/common.json          -- language-neutral facts (versions, ids, urls)
    .readme/lang_<code>.json     -- localized README strings and the instruction_* keys
    .readme/template_readme.md   -- README skeleton with {{ placeholders }}
    .changelog/lang_<code>.json  -- localized changelog labels and per-version data
    .changelog/template_changelog.md
    .readme/template_plugin_instruction.md -- plugin-center instruction skeleton; it can only use
                                  the instruction_* keys (D:/idea-projects/AUTOJS6_PLUGIN_INSTRUCTION_AGENTS.md)

Outputs:
    .readme/README-<code>.md     -- one README per language
    README.md                    -- repository root, default language copy
    app/src/main/assets/doc/CHANGELOG-<code>.md
    app/src/main/res/raw*/plugin_instruction.md -- plugin-center instruction, 10 locales plus the English default

Edit the JSON sources, never the generated markdown.
"""
import argparse
import sys
import json
import re
from pathlib import Path


LANGUAGE_CODES = [
    "zh-Hans",
    "zh-Hant-HK",
    "zh-Hant-TW",
    "en",
    "fr",
    "es",
    "ja",
    "ko",
    "ru",
    "ar",
]
LANGUAGE_CODE_DEFAULT = "zh-Hans"


ROOT = Path(__file__).resolve().parents[1]
README_DIR = ROOT / ".readme"
CHANGELOG_DIR = ROOT / ".changelog"
ANDROID_CHANGELOG_DIR = ROOT / "app/src/main/assets/doc"
TEMPLATE_PATTERN = re.compile(r"\{\{\s*([A-Za-z0-9_$.-]+)\s*\}\}")

ANDROID_INSTRUCTION_DIRECTORIES = {
    "zh-Hans": "raw-zh",
    "zh-Hant-HK": "raw-zh-rHK",
    "zh-Hant-TW": "raw-zh-rTW",
    "en": "raw-en",
    "fr": "raw-fr",
    "es": "raw-es",
    "ja": "raw-ja",
    "ko": "raw-ko",
    "ru": "raw-ru",
    "ar": "raw-ar",
}
ANDROID_INSTRUCTION_DEFAULT_LANGUAGE = "en"

# Plugin-center instruction copy lives in its own keys and never borrows README fields.
INSTRUCTION_KEY_PREFIX = "instruction_"
INSTRUCTION_LIST_KEYS = [
    "instruction_start_steps",
    "instruction_features",
    "instruction_script_notes",
    "instruction_requirements",
]
INSTRUCTION_FAQ_KEY = "instruction_faq"
INSTRUCTION_REQUIRED_KEYS = [
    "instruction_p_what",
    "instruction_h3_start",
    "instruction_start_steps",
    "instruction_h3_requirements",
    "instruction_requirements",
]


def load_json(path: Path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def render_template(text: str, values: dict) -> str:
    def replace(match):
        key = match.group(1).strip()
        if key not in values:
            raise KeyError(f"Missing template value: {key}")
        return str(values[key])

    return TEMPLATE_PATTERN.sub(replace, text)


def render_dynamic(value, values: dict):
    if isinstance(value, dict):
        return {key: render_dynamic(item, values) for key, item in value.items()}
    if isinstance(value, list):
        return [render_dynamic(item, values) for item in value]
    if isinstance(value, str):
        return render_template(value, values)
    return value


def validate_language_keys(raw_languages: dict):
    expected = list(raw_languages[LANGUAGE_CODE_DEFAULT].keys())
    for code in LANGUAGE_CODES:
        actual = list(raw_languages[code].keys())
        if actual != expected:
            raise ValueError(
                f"README locale key/order mismatch for {code}: "
                f"expected {expected}, actual {actual}"
            )


def shape_of(value):
    if isinstance(value, dict):
        return ("dict", tuple(sorted(value)))
    if isinstance(value, list):
        return ("list", len(value), tuple(shape_of(item) for item in value))
    return type(value).__name__


def validate_instruction_sources(raw_languages):
    reference = {k: v for k, v in raw_languages[LANGUAGE_CODE_DEFAULT].items() if k.startswith(INSTRUCTION_KEY_PREFIX)}
    for code, content in raw_languages.items():
        instruction = {k: v for k, v in content.items() if k.startswith(INSTRUCTION_KEY_PREFIX)}
        for key in INSTRUCTION_REQUIRED_KEYS:
            if key not in instruction:
                raise ValueError(f"Instruction language {code!r} is missing {key!r}")
        if set(instruction) != set(reference):
            raise ValueError(f"Instruction keys of {code!r} differ from {LANGUAGE_CODE_DEFAULT!r}: {sorted(set(instruction) ^ set(reference))}")
        for key, value in instruction.items():
            if shape_of(value) != shape_of(reference[key]):
                raise ValueError(f"Instruction field {key!r} of {code!r} does not match the {LANGUAGE_CODE_DEFAULT!r} shape")
            if key in INSTRUCTION_LIST_KEYS:
                valid = isinstance(value, list) and value and all(isinstance(item, str) and item for item in value)
            elif key == INSTRUCTION_FAQ_KEY:
                valid = isinstance(value, list) and value and all(
                    isinstance(item, dict) and set(item) == {"q", "a"} and all(isinstance(text, str) and text for text in item.values())
                    for item in value
                )
            else:
                valid = isinstance(value, str) and value
            if not valid:
                raise ValueError(f"Instruction field {key!r} of {code!r} is empty or malformed")
            # UI names are quoted with ASCII double quotes; an odd count means a quote was swallowed on the way in.
            texts = [value] if isinstance(value, str) else [
                text for item in value for text in (item.values() if isinstance(item, dict) else [item])
            ]
            for text in texts:
                if text.count('"') % 2:
                    raise ValueError(f"Instruction field {key!r} of {code!r} has an unpaired double quote: {text[:60]!r}")


def validate_changelog_keys(raw_changelogs: dict):
    expected_labels = [
        "changelog_label_hint",
        "changelog_label_feature",
        "changelog_label_fix",
        "changelog_label_improvement",
        "changelog_label_dependency",
        "$data",
    ]
    expected_versions = list(raw_changelogs[LANGUAGE_CODE_DEFAULT]["$data"].keys())
    for code in LANGUAGE_CODES:
        actual_labels = list(raw_changelogs[code].keys())
        if actual_labels != expected_labels:
            raise ValueError(
                f"Changelog locale key/order mismatch for {code}: "
                f"expected {expected_labels}, actual {actual_labels}"
            )
        actual_versions = list(raw_changelogs[code]["$data"].keys())
        if actual_versions != expected_versions:
            raise ValueError(
                f"Changelog version/order mismatch for {code}: "
                f"expected {expected_versions}, actual {actual_versions}"
            )


def bullet_list(items):
    return "\n".join(f"- {item}" for item in items)


def numbered_list(items):
    return "\n".join(f"{index}. {item}" for index, item in enumerate(items, start=1))


def markdown_link(label, url):
    return f"[{label}]({url})"


def load_languages():
    common = load_json(README_DIR / "common.json")
    raw_languages = {
        code: load_json(README_DIR / f"lang_{code}.json") for code in LANGUAGE_CODES
    }
    raw_changelogs = {
        code: load_json(CHANGELOG_DIR / f"lang_{code}.json") for code in LANGUAGE_CODES
    }
    validate_language_keys(raw_languages)
    validate_instruction_sources(raw_languages)
    validate_changelog_keys(raw_changelogs)

    languages = {}
    changelogs = {}
    for code in LANGUAGE_CODES:
        merged_language = {**common, **raw_languages[code]}
        languages[code] = render_dynamic(merged_language, merged_language)

        changelog_values = {
            key: value for key, value in raw_changelogs[code].items() if key != "$data"
        }
        changelog_values = render_dynamic(changelog_values, changelog_values)
        changelogs[code] = {
            "values": changelog_values,
            "data": render_dynamic(
                raw_changelogs[code]["$data"],
                {**common, **changelog_values},
            ),
        }
    return languages, changelogs


def format_changelog_items(changelog, limit=None):
    values = changelog["values"]
    chunks = []
    for index, (version_name, item) in enumerate(changelog["data"].items()):
        if limit is not None and index >= limit:
            break
        lines = [
            f"# {version_name}",
            "",
            f"###### {item['released_date']}",
            "",
        ]
        for category in ["hint", "feature", "fix", "improvement", "dependency"]:
            for item_text in item.get(category, []):
                lines.append(f"* `{values[f'changelog_label_{category}']}` {item_text}")
        chunks.append("\n".join(lines).rstrip())
    return "\n\n".join(chunks).rstrip() + "\n"


def build_language_list(target_code, languages):
    repo_url = languages[target_code]["repo_url"]
    default_branch = languages[target_code]["default_branch"]
    lines = []
    for code in LANGUAGE_CODES:
        content = languages[code]
        label = f"{content['$name']} [{code}]"
        if code == target_code:
            lines.append(f"- {label} # {content['text_current_lowercase']}")
        else:
            lines.append(
                f"- {markdown_link(label, f'{repo_url}/blob/{default_branch}/.readme/README-{code}.md')}"
            )
    return "\n".join(lines)


def instruction_faq(items):
    return "\n\n".join(f"**{item['q']}**\n\n{item['a']}" for item in items)


def build_instruction_values(code, languages):
    """Only instruction_* keys reach the instruction template, so it cannot borrow README copy."""
    values = {key: value for key, value in languages[code].items() if key.startswith(INSTRUCTION_KEY_PREFIX)}
    for key in INSTRUCTION_LIST_KEYS:
        if key in values:
            render = numbered_list if key == "instruction_start_steps" else bullet_list
            values[f"placeholder_{key}"] = render(values[key])
    if INSTRUCTION_FAQ_KEY in values:
        values[f"placeholder_{INSTRUCTION_FAQ_KEY}"] = instruction_faq(values[INSTRUCTION_FAQ_KEY])
    return values


def build_readme_values(code, languages, changelogs):
    content = dict(languages[code])
    repo_url = content["repo_url"]
    default_branch = content["default_branch"]
    content["placeholder_ul_languages_all_supported"] = build_language_list(code, languages)
    content["placeholder_features"] = bullet_list(content["features"])
    content["placeholder_boundaries"] = bullet_list(content["boundaries"])
    content["placeholder_runtime_available"] = bullet_list(content["runtime_available"])
    content["placeholder_runtime_unavailable"] = bullet_list(content["runtime_unavailable"])
    content["placeholder_security_limits"] = bullet_list(content["security_limits"])
    content["placeholder_latest_release_history"] = format_changelog_items(
        changelogs[code], limit=3
    ).rstrip()
    content["placeholder_read_more_in_changelog_md"] = markdown_link(
        f"CHANGELOG-{code}.md",
        f"{repo_url}/blob/{default_branch}/app/src/main/assets/doc/CHANGELOG-{code}.md",
    )
    return content


GENERATED = {}


def write_text(path: Path, content: str):
    GENERATED[path] = content


def finish_outputs(artifacts, check):
    drift = [p for p, text in artifacts.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    if check:
        for path in drift:
            print(f"Out of date: {path}", file=sys.stderr)
        return 1 if drift else 0
    for path, text in artifacts.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8", newline="\n")
    return 0


def generate_readmes(languages, changelogs):
    template = (README_DIR / "template_readme.md").read_text(encoding="utf-8")
    for code in LANGUAGE_CODES:
        output = render_template(template, build_readme_values(code, languages, changelogs))
        if TEMPLATE_PATTERN.search(output):
            raise ValueError(f"Unresolved README placeholder for {code}")
        write_text(README_DIR / f"README-{code}.md", output)
        if code == LANGUAGE_CODE_DEFAULT:
            write_text(ROOT / "README.md", output)


def generate_changelogs(languages, changelogs):
    template = (CHANGELOG_DIR / "template_changelog.md").read_text(encoding="utf-8")
    for code in LANGUAGE_CODES:
        values = dict(languages[code])
        values["placeholder_release_history"] = format_changelog_items(
            changelogs[code]
        ).rstrip()
        output = render_template(template, values)
        if TEMPLATE_PATTERN.search(output):
            raise ValueError(f"Unresolved changelog placeholder for {code}")
        write_text(ANDROID_CHANGELOG_DIR / f"CHANGELOG-{code}.md", output)


def generate_instructions(languages):
    template = (README_DIR / "template_plugin_instruction.md").read_text(encoding="utf-8")
    resource_dir = ROOT / "app" / "src" / "main" / "res"
    for code in LANGUAGE_CODES:
        output = render_template(template, build_instruction_values(code, languages))
        write_text(resource_dir / ANDROID_INSTRUCTION_DIRECTORIES[code] / "plugin_instruction.md", output)
        if code == ANDROID_INSTRUCTION_DEFAULT_LANGUAGE:
            write_text(resource_dir / "raw" / "plugin_instruction.md", output)


def validate_root_documents(root):
    extras = sorted(
        path.name for path in root.iterdir()
        if path.is_file() and path.name != "README.md"
        and re.fullmatch(r"(?:README|CHANGELOG)(?:[._-].*)?", path.name, re.IGNORECASE)
    )
    if extras:
        raise SystemExit(
            "Unexpected root documentation: " + ", ".join(extras)
            + ". Keep only README.md at the root; use .readme/, app/src/main/assets/doc/, or docs/."
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="check generated content without writing")
    args = parser.parse_args(argv)
    GENERATED.clear()
    validate_root_documents(ROOT)
    if LANGUAGE_CODE_DEFAULT not in LANGUAGE_CODES:
        raise ValueError(f"Default language code {LANGUAGE_CODE_DEFAULT!r} is not supported")
    languages, changelogs = load_languages()
    generate_changelogs(languages, changelogs)
    generate_readmes(languages, changelogs)
    generate_instructions(languages)
    result = finish_outputs(GENERATED, args.check)
    print(f"MARKDOWN_{'FAIL' if result else 'OK'} artifacts={len(GENERATED)} mode={'check' if args.check else 'write'}")
    return result


if __name__ == "__main__":
    sys.exit(main())
