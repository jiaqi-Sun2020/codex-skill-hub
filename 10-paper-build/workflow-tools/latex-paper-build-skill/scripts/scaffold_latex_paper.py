#!/usr/bin/env python3
"""Create a modular LaTeX paper framework from an existing manuscript."""

from __future__ import annotations

import argparse
import re
import shutil
import stat
import sys
from dataclasses import dataclass
from pathlib import Path


ENCODINGS = ("utf-8-sig", "utf-8", "gb18030", "cp936")
FIGURE_EXTENSIONS = (".pdf", ".png", ".jpg", ".jpeg", ".eps")


@dataclass
class DocumentParts:
    preamble: str
    frontmatter: str
    sections_text: str
    backmatter: str
    trailing: str


@dataclass
class SectionFile:
    title: str
    filename: str
    content: str


def read_text(path: Path) -> tuple[str, str]:
    for encoding in ENCODINGS:
        try:
            return path.read_text(encoding=encoding), encoding
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Cannot decode {path} safely; confirm its encoding and convert a copy to UTF-8")


def visible(text: str) -> str:
    """Mask ordinary TeX comments without changing source offsets."""
    return re.sub(r"\\.|%[^\n]*", lambda m: " " * len(m[0]) if m[0][0] == "%" else m[0], text)


def checked_path(path: Path) -> Path:
    """Check each lexical component before resolving aliases, including link/.. ."""
    path = path.absolute()
    for part in (*reversed(path.parents), path):
        try:
            meta = part.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(meta.st_mode) or getattr(meta, "st_file_attributes", 0) & 0x400:
            raise ValueError(f"Linked/reparse path: {part}; use an unlinked local path")
        if part != path and not stat.S_ISDIR(meta.st_mode):
            raise ValueError(f"Not a directory: {part}")
    return path.resolve()


def split_document(text: str) -> DocumentParts:
    active = visible(text)
    begins = list(re.finditer(r"\\begin\{document\}", active))
    ends = list(re.finditer(r"\\end\{document\}", active))
    if len(begins) != 1 or len(ends) != 1 or begins[0].end() > ends[0].start():
        raise ValueError("Expected one complete document; split manually")
    begin, end = begins[0], ends[0]
    preamble = text[:begin.start()]
    body = text[begin.end():end.start()]
    mask = active[begin.end():end.start()]
    title = re.search(r"\\maketitle\b", mask)
    cut = title.end() if title else 0
    bib = re.search(r"(?m)^[ \t]*\\bibliography(?:style)?\b", mask[cut:])
    tail = cut + bib.start() if bib else len(body)
    return DocumentParts(preamble, body[:cut], body[cut:tail], body[tail:], text[end.end():])


def clean_title(title: str) -> str:
    title = re.sub(r"\\[A-Za-z]+\*?(?:\[[^\]]*\])?", "", title)
    title = title.replace(r"\_", "_")
    return re.sub(r"\s+", " ", title).strip()


def slug_for_title(title: str, index: int) -> str:
    hints = {
        "introduction": "introduction",
        "theoretical background": "background",
        "background": "background",
        "qwta model": "model",
        "model": "model",
        "experiment": "experiments",
        "experiments": "experiments",
        "conclusion": "conclusion",
    }
    lowered = clean_title(title).lower()
    for key, value in hints.items():
        if key.lower() in lowered or key in title:
            return f"{index:02d}_{value}.tex"

    tokens = re.findall(r"[A-Za-z0-9]+", lowered)
    slug = "_".join(tokens[:4]) if tokens else "section"
    return f"{index:02d}_{slug}.tex"


def split_sections(sections_text: str) -> list[SectionFile]:
    section_re = re.compile(r"(?m)^\\section\*?\{([^}]*)\}")
    matches = list(section_re.finditer(visible(sections_text)))

    if not matches:
        return [SectionFile("Body", "01_body.tex", sections_text.strip())]

    files: list[SectionFile] = []
    prefix = sections_text[: matches[0].start()].strip()
    if prefix:
        files.append(SectionFile("Preface", "00_preface.tex", prefix))

    for idx, match in enumerate(matches, start=1):
        next_start = matches[idx].start() if idx < len(matches) else len(sections_text)
        title = clean_title(match.group(1)) or f"Section {idx}"
        files.append(
            SectionFile(
                title=title,
                filename=slug_for_title(title, idx),
                content=sections_text[match.start() : next_start].strip(),
            )
        )
    return files


def extract_packages(text: str) -> list[str]:
    packages: list[str] = []
    for match in re.finditer(r"\\usepackage(?:\[[^\]]*\])?\{([^}]+)\}", text):
        packages.extend(part.strip() for part in match.group(1).split(","))
    return packages


GRAPHIC = re.compile(r"\\includegraphics\*?\s*(?:\[[^\]]*\]\s*)?\{([^{}]+)\}")
BIB = re.compile(r"\\bibliography\s*\{([^{}]*)\}")


def extract_bibliographies(text: str) -> list[str]:
    return [part.strip() for m in BIB.finditer(visible(text)) for part in m[1].split(",")]


def inspect_report(source: Path, text: str, encoding: str, databases: list[Path]) -> str:
    text = visible(text)
    docclass = re.search(r"\\documentclass(?:\[[^\]]*\])?\{([^}]+)\}", text)
    class_line = docclass.group(0) if docclass else "(not found)"
    packages = extract_packages(text)
    sections = [clean_title(m.group(1)) for m in re.finditer(r"(?m)^\\section\*?\{([^}]*)\}", text)]
    graphics = [m[1].strip() for m in GRAPHIC.finditer(text)]
    bibliographies = extract_bibliographies(text)
    labels = re.findall(r"\\label\{([^}]+)\}", text)
    duplicate_labels = sorted({label for label in labels if labels.count(label) > 1})

    warnings: list[str] = []
    if databases and bibliographies and len(databases) != len(bibliographies):
        warnings.append("Check the explicit --bib mapping against all declared databases.")
    if duplicate_labels:
        warnings.append(f"Duplicate labels: {', '.join(duplicate_labels)}")
    if "ctex" in packages or "fontspec" in packages:
        warnings.append("Use XeLaTeX or LuaLaTeX because the paper loads ctex/fontspec.")

    lines = [
        "# LaTeX Paper Structure Report",
        "",
        f"- Source: `{source}`",
        f"- Encoding read as: `{encoding}`",
        f"- Document class: `{class_line}`",
        f"- Packages: {', '.join(f'`{p}`' for p in packages) if packages else '(none found)'}",
        f"- Bibliography commands: {', '.join(f'`{b}`' for b in bibliographies) if bibliographies else '(none found)'}",
        "- Resolved or supplied databases: " + (", ".join(map(str, databases)) or "(none checked)"),
        "",
        "## Top-Level Sections",
        "",
    ]
    lines.extend(f"{idx}. {title}" for idx, title in enumerate(sections, start=1))
    if not sections:
        lines.append("(none found)")

    lines.extend(["", "## Referenced Figures", ""])
    lines.extend(f"- `{item}`" for item in graphics)
    if not graphics:
        lines.append("(none found)")

    lines.extend(["", "## Warnings", ""])
    lines.extend(f"- {warning}" for warning in warnings)
    if not warnings:
        lines.append("- None")

    return "\n".join(lines) + "\n"


def literal_path(folder: Path, name: str) -> Path:
    if (not name or re.search(r"[\\{}%#$^~&:*?<>|\x00-\x1f]", name)
            or Path(name).anchor or name.endswith((".", " "))):
        raise ValueError(f"Unsupported path {name!r}; resolve manually to a literal relative path")
    path = checked_path(folder / name)
    if not path.is_relative_to(folder):
        raise ValueError(f"Source escape: {name} outside {folder}; provide a local copy")
    return path


def resolve_graphic_path(folder: Path, name: str) -> Path:
    path = literal_path(folder, name)
    candidates = [path]
    if not path.suffix:
        candidates.extend(checked_path(path.with_suffix(ext)) for ext in FIGURE_EXTENSIONS)
    found = [p for p in candidates if p.is_file()]
    if len(found) != 1:
        raise ValueError(f"Missing or ambiguous graphic {path}: {found}; specify one existing filename")
    return found[0]


def bibliography_paths(source: Path, active: str, provided: str | None) -> list[Path]:
    names = extract_bibliographies(active)
    count = len(re.findall(r"\\bibliography\b", active))
    if (count > 1 or count != len(BIB.findall(active)) or any(not n for n in names)
            or re.search(r"\\(?:addbibresource|printbibliography|addglobalbib|addsectionbib)\b", active)
            or "biblatex" in extract_packages(active)):
        raise ValueError(f"{source}: unsupported bibliography; review manually (one literal BibTeX list)")
    if provided and len(names) > 1:
        raise ValueError(f"{source}: single --bib cannot replace {names}; supply all declared sources")
    if any(re.search(r"[\\{}%#$^~\n]", n) for n in names):
        raise ValueError(f"{source}: dynamic bibliography {names}; resolve manually")
    if provided:
        paths = [checked_path(Path(provided))]
    else:
        paths = [literal_path(source.parent, n if n.endswith(".bib") else n + ".bib") for n in names]
    for path in paths:
        if not path.is_file() or path.suffix != ".bib" or not re.fullmatch(r"[\w.+-]+", path.name):
            raise ValueError(f"{source}: missing or unsafe BibTeX database {path}; supply the exact .bib")
    return paths


def check_keys(databases: list[Path]) -> None:
    # A conservative check of ordinary entry headers, not validation of arbitrary BibTeX.
    seen = {}
    for db in databases:
        text = re.sub(r"(?m)^[ \t]*%.*$", "", read_text(db)[0])
        entries = re.compile(r"@([a-zA-Z]+)\s*([{(])")
        pos = 0
        while entry := entries.search(text, pos):
            pos = entry.end()
            if entry[1].lower() in ("string", "comment", "preamble"):
                # An inactive block can contain entire old entries, including nested braces.
                opening = entry[2]
                closing = "}" if opening == "{" else ")"
                depth = 1
                while pos < len(text) and depth:
                    if text[pos] == "\\":
                        pos += 2
                        continue
                    if text[pos] == opening:
                        depth += 1
                    elif text[pos] == closing:
                        depth -= 1
                    pos += 1
                if depth:
                    raise ValueError(f"{db}: check unterminated @{entry[1]} block manually")
                continue
            header = re.compile(r"\s*([^,\s{}()]+)\s*,").match(text, entry.end())
            if not header:
                raise ValueError(f"{db}: check ambiguous entry manually near offset {entry.start()}")
            key = header[1].casefold()
            if key in seen:
                raise ValueError(f"Duplicate citation key {key}: {seen[key]} and {db}; reconcile manually")
            seen[key] = db


def plan_resources(source: Path, text: str, out: Path, provided: str | None, copy_figures: bool):
    """One source map for the entire document. Never execute TeX to infer a filename."""
    active = visible(text)
    if re.search(r"\\(?:(?:input|include|subfile|import|verb)\b|begin\{verbatim\})", active):
        raise ValueError(f"{source}: review includes/verbatim manually; supply a monolithic manuscript")
    copies = {}
    origins = {}

    def register(path, folder, match):
        dest = out / folder / path.name
        at = f"{source}:{1 + text.count(chr(10), 0, match.start())}" if match else "--bib"
        key = (folder, path.name.casefold())
        if key in origins:
            prior, location = origins[key]
            if folder == "references" or not path.samefile(copies[prior]):
                raise ValueError(f"Target collision {prior}: {copies[prior]} ({location}) vs "
                                 f"{path} ({at}); disambiguate source names before import")
            return prior
        origins[key] = (dest, at)
        copies[dest] = path
        return dest

    edits = []
    if copy_figures:
        matches = list(GRAPHIC.finditer(active))
        if (len(matches) != len(re.findall(r"\\includegraphics\b", active))
                or re.search(r"\\(?:graphicspath|DeclareGraphicsExtensions|DeclareGraphicsRule)\b", active)):
            raise ValueError(f"{source}: resolve graphic lookup manually; use explicit literal paths")
        for match in matches:
            path = resolve_graphic_path(source.parent, match[1].strip())
            dest = register(path, "figures", match)
            edits.append((*match.span(1), "figures/" + dest.name))

    databases = bibliography_paths(source, active, provided)
    if databases:
        bib = BIB.search(active)
        names = ",".join("references/" + register(p, "references", bib).stem for p in databases)
        check_keys(databases)
        if bib:
            edits.append((*bib.span(1), names))
        else:
            end = active.rfind(r"\end{document}")
            style = "" if r"\bibliographystyle" in active else "\\bibliographystyle{plain}\n"
            edits.append((end, end, "\n" + style + "\\bibliography{" + names + "}\n"))
    for start, stop, replacement in sorted(edits, reverse=True):
        text = text[:start] + replacement + text[stop:]
    return text, copies, databases


def latexmkrc() -> str:
    return r"""
$pdf_mode = 5;
$out_dir = 'build';
$xelatex = 'xelatex -interaction=nonstopmode -file-line-error %O %S';
$bibtex = 'bibtex %O %B';
"""


def main_tex(section_files: list[SectionFile]) -> str:
    section_inputs = "\n".join(
        f"\\input{{sections/{Path(section.filename).stem}}}" for section in section_files
    )
    return f"""
% Auto-generated modular entry point.
\\input{{preamble}}

\\begin{{document}}

\\input{{frontmatter}}

{section_inputs}

\\input{{backmatter}}

\\end{{document}}
"""


def plan_scaffold(source: Path, out: Path, bib: str | None, copy_figures: bool, force: bool):
    text, encoding = read_text(source)
    rewritten, files, databases = plan_resources(source, text, out, bib, copy_figures)
    parts = split_document(rewritten)
    sections = split_sections(parts.sections_text)
    if out.exists() and any(out.iterdir()) and not force:
        raise FileExistsError(f"{out} is not empty; choose a fresh output or review before --force")
    files.update({
        out / "preamble.tex": parts.preamble,
        out / "frontmatter.tex": parts.frontmatter,
        out / "backmatter.tex": parts.backmatter,
        out / "main.tex": main_tex(sections) + parts.trailing,
        out / "latexmkrc": latexmkrc(),
        out / "notes/paper_context.md": inspect_report(source, text, encoding, databases),
    })
    for section in sections:
        files[out / "sections" / section.filename] = section.content
    dirs = [out / name for name in ("sections", "references", "notes", "build")]
    return files, dirs, visible(text)


def publish(root: Path, files: dict[Path, str | Path], dirs: list[Path], inputs: list[Path], force: bool):
    """Preflight all known writes, including the caller's stages. Not a transaction."""
    sources = set(inputs) | {v for v in files.values() if isinstance(v, Path)}
    preserved = set()
    for dest in [root, *dirs, *files]:
        resolved = checked_path(dest)
        if not resolved.is_relative_to(root) or resolved in sources:
            raise ValueError(f"Unsafe or overlapping destination {dest}; use a separate output")
        if not dest.exists():
            continue
        if dest in files:
            if not dest.is_file() or dest.stat().st_nlink > 1:
                raise ValueError(f"Expected an unshared regular file at {dest}; use a fresh output")
            if not force:
                raise FileExistsError(f"Destination already exists: {dest}")
            # A config is not proof of ownership. Even on a forced refresh or reimport,
            # retain identical manuscript files and never replace divergent author work.
            if dest.suffix in (".tex", ".bib") or dest.name == "latexmkrc":
                value = files[dest]
                current = dest.read_bytes()
                if isinstance(value, Path):
                    matches = current == value.read_bytes()
                else:
                    matches = current.replace(b"\r\n", b"\n") == (value.strip() + "\n").encode("utf-8")
                if not matches:
                    raise ValueError(f"Manuscript conflict at {dest}; --force cannot replace differing "
                                     "content. Generate in a fresh directory and compare the files")
                preserved.add(dest)
        elif not dest.is_dir():
            raise ValueError(f"Not a directory: {dest}")

    for directory in dirs:
        directory.mkdir(parents=True, exist_ok=True)
    for dest, value in files.items():
        if dest in preserved:
            continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(value, Path):
            shutil.copy2(value, dest)
        else:
            with dest.open("w" if force else "x", encoding="utf-8") as stream:
                stream.write(value.strip() + "\n")


def scaffold(args: argparse.Namespace) -> None:
    source = checked_path(Path(args.source))
    if args.inspect_only:
        text, encoding = read_text(source)
        print(inspect_report(source, text, encoding, [Path(args.bib)] if args.bib else []), end="")
        return

    out_dir = checked_path(Path(args.out))
    files, dirs, _ = plan_scaffold(source, out_dir, args.bib, args.copy_figures, args.force)
    dirs.append(out_dir / "figures")  # Preserve the standalone scaffold's layout.
    publish(out_dir, files, dirs, [source], args.force)
    print(f"Created LaTeX framework: {out_dir}")
    print(f"Sections: {sum(p.parent == out_dir / 'sections' for p in files)}")
    print(f"Report: {out_dir / 'notes' / 'paper_context.md'}")


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="Path to the source .tex file.")
    parser.add_argument("--bib", help="Path to the bibliography file to use in the generated framework.")
    parser.add_argument("--out", required=False, help="Output directory for the generated framework.")
    parser.add_argument("--paper-key", help="Reserved for future project-specific profiles.")
    parser.add_argument("--copy-figures", action="store_true", help="Copy referenced graphics into figures/.")
    parser.add_argument("--inspect-only", action="store_true", help="Print an inspection report without writing files.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing generated files.")
    args = parser.parse_args(argv)
    if not args.inspect_only and not args.out:
        parser.error("--out is required unless --inspect-only is used")
    return args


if __name__ == "__main__":
    try:
        scaffold(parse_args(sys.argv[1:]))
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
