---
name: sqa-evidence-naming
description: Use when naming, renaming, storing or validating any QA screenshot or evidence file (actual, annotated, combined, retest), when choosing the SQA-Evidence folder for it, or when checking that Google Drive filenames and the evidence Reference links match the files on disk.
---

# Skill: Screenshot & Evidence Naming

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Role
Evidence file management. This skill is the **single source of truth** for evidence filenames and folders; every other sqa-* skill uses it.

## 2. Filename
```
[IssueID]_[Module]_[Feature]_[EvidenceType]_[Sequence].png
```
| Part | Rule | Examples |
|---|---|---|
| IssueID | Exactly as in the issue list (letters, digits, hyphens). New issue without a tracker scheme: `BUG-NNN`, the next number after the highest ID already in the issue list. Use the **original** issue ID for retest evidence; `RET-NNN` only when the workbook gives retests their own ID. | `BUG-001`, `BUG-0142`, `JIRA-88` |
| Module | One PascalCase segment, `[A-Za-z0-9]+` | `Admin`, `Vendor`, `Pos` |
| Feature | One PascalCase segment. Put viewport, language or theme context at its end when it matters. | `Login`, `OrderTotal`, `CheckoutMobile375`, `InvoiceArabicDark` |
| EvidenceType | `Actual` (the original, untouched capture; `BUG-001_original.png` in other schemes), `Annotated` (separate copy with marks; `BUG-001_annotated.png` in other schemes), `Combined` (several screenshots in one image), `Retest` (untouched capture during retest), `RetestAnnotated` (annotated retest copy) | |
| Sequence | Two digits from `01`. An annotated file uses the same number as the actual file it marks (`Actual_01` ↔ `Annotated_01`). | `01`, `02` |

Viewport tokens for Feature: `Mobile375`, `Mobile390`, `Tablet`, `Laptop`, `Desktop`.

Examples:
```
BUG-001_Admin_Login_Actual_01.png
BUG-001_Admin_Login_Annotated_01.png
BUG-002_Vendor_Order_Combined_01.png
BUG-001_Admin_Login_Retest_01.png
BUG-001_Admin_Login_RetestAnnotated_01.png
```

Validation regex (use everywhere):
```
^[A-Za-z][A-Za-z0-9]*(-[A-Za-z0-9]+)*_[A-Za-z0-9]+_[A-Za-z0-9]+_(Actual|Annotated|Combined|Retest|RetestAnnotated)_\d{2,}\.png$
```

## 3. Folders (relative to the project root or the provided resource folder)
```
SQA-Evidence/
  Issues/<IssueID>/       Actual, Annotated, Combined
  Retesting/<IssueID>/    Retest, RetestAnnotated
```
Create folders when missing. The same filenames are used on Google Drive (see sqa-drive-upload).

## 4. Rules
- Every filename is unique. **Never overwrite**: if the name exists, take the next free Sequence. The one exception is an annotated or combined copy rejected by the quality check (sqa-evidence-integrity §5): it is deleted and regenerated under the same name.
- No spaces, underscores inside a part, or special characters; no generic names (`screenshot1.png`, `image2.png`, `final.png`).
- Original, annotated and combined files stay separate and distinguishable by EvidenceType.
- Filenames identify the files on disk, on Drive (identical name) and in the bug register and reports. An Excel or issue-file **Reference cell holds the files' direct links, not their names** (sqa-drive-upload).
- Renaming a file means renaming its Drive copy and rebuilding its Reference links in the same step. Never leave one out of step.

## 5. Helper (Python, no extra libraries)
```python
import os, re
NAME_RE = re.compile(r"[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*_[A-Za-z0-9]+_[A-Za-z0-9]+_"
                     r"(Actual|Annotated|Combined|Retest|RetestAnnotated)_\d{2,}\.png")
RETEST = {"Retest", "RetestAnnotated"}

def evidence_path(name, root="SQA-Evidence"):
    m = NAME_RE.fullmatch(name)
    if not m: raise ValueError(f"bad evidence filename {name!r}")
    issue_id = name.split("_", 1)[0]
    return os.path.join(root, "Retesting" if m.group(1) in RETEST else "Issues", issue_id, name)

def next_name(issue_id, module, feature, etype, root="SQA-Evidence"):
    """First unused sequence for this issue/module/feature/type: never overwrites."""
    seq = 1
    while os.path.exists(evidence_path(f"{issue_id}_{module}_{feature}_{etype}_{seq:02d}.png", root)): seq += 1
    path = evidence_path(f"{issue_id}_{module}_{feature}_{etype}_{seq:02d}.png", root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return os.path.basename(path), path
```
For an annotated copy, reuse the Sequence of its actual file instead of calling `next_name` (`name.replace("_Actual_", "_Annotated_")`, `"_Retest_"` → `"_RetestAnnotated_"`).

## 6. Checklist
- [ ] Filename matches the regex
- [ ] Issue ID matches the issue list
- [ ] File is in the right `SQA-Evidence/` subfolder
- [ ] Nothing overwritten
- [ ] Annotated Sequence matches its actual file
- [ ] Drive filename identical to the local filename
- [ ] Every Reference link points to this issue's file (`bad_reference_lines` in sqa-drive-upload returns nothing)
