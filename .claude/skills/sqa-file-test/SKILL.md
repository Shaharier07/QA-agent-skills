---
name: sqa-file-test
description: Use when the application reads or creates files - CSV or Excel imports, PDF invoices and reports, exports, image conversion, document generation, scheduled file exchange - to test that content, encoding, totals, error lines, partial failures, large files and repeated imports are handled correctly.
---

# Skill: File Processing Testing

> **Start with `sqa-hero`.** It selects this skill and plans the run. The shared rules in `.claude/rules/` apply (no Pass without execution, no silent skip, evidence and duplicate checks for every issue, no production writes without authorisation, CPU limit, no claim without evidence). If they are not in your context, read them first.
>
> **Screenshot Information Preservation Rule (mandatory):**
> - Never blur, mask, hide, redact, pixelate, or remove any original information from bug evidence screenshots.
> - Preserve all original visible text, data, UI elements, and information exactly as displayed.
> - During screenshot annotation, do not cover or obstruct any original information.
> - Annotations must only highlight the bug without hiding any screenshot content.
> - Always preserve the original screenshot information.
> - Zero tolerance: a screenshot that breaks this rule is rejected and regenerated from the untouched original. Full policy and quality check: `sqa-evidence-integrity §5`.

## 1. Purpose and scope
Shows whether files go in and come out complete and right.
- **In scope:** imports, exports, generated documents, conversions, jobs that work on files, error lists, repeats.
- **Not in scope (owner):** dangerous files and access to them → sqa-upload-security-test. The upload control on the page → sqa-functional-test. The numbers in a report → sqa-calculation-test supplies the expected values.

## 2. When to activate
- Import, export, invoices, labels, certificates, statements, media conversion.
- A change of template, library, format, language or the job that does the work.

## 3. Required inputs
- The format description: columns, types, required fields, separator, encoding, maximum size and number of lines.
- The rule for errors: refuse everything, or take the good lines?
- Sample files without real personal data.

**Preconditions:**
- Imports write data. Write permission exists, and the records are registered.
- It is known how to recognise imported records, such as a mark in a field.

## 4. Workflow
1. **Reference file.** Make a small file by hand whose result you know line by line.
2. **Import it** and compare each record field by field. Compare the number of lines, records and reported results.
3. **Encoding and format.** UTF-8 with and without BOM, Bangla and Arabic text, emoji, commas and line breaks inside a field, decimal comma, date formats, leading zeros in numbers such as `00123`.
4. **Error lines.** One bad line first, in the middle and last. The message names the line and the reason, and the rule from §3 holds.
5. **Limits.** One line, maximum, maximum + 1, empty file, heading only.
6. **Repeat.** The same file twice: no doubles, or a clear question first.
7. **Interruption.** Close the page during a long import. The job finishes or stops cleanly, and its state can be seen.
8. **Export.** Open it in the program users have. Compare lines, sums, filters, hidden columns and headings with the page.
9. **Documents.** Page breaks, long tables, long names, fonts for every language, totals, the right number and date, and the second download equals the first.
10. **There and back.** Export, import into a separate test area, and compare.

**Scenarios:**

| Type | Scenario | Expected result |
|---|---|---|
| Positive | Reference file | Every record right, and the numbers agree |
| Positive | Export with a filter | Exactly the filtered records |
| Negative | Wrong columns or wrong format | Refused with a clear message, nothing saved |
| Negative | One bad line of 100 | As the rule says, and the line is named |
| Boundary / edge | Maximum size, and one line more | Accepted; refused |
| Boundary / edge | `00123`, `1,5`, `01/02/2027` | Kept or read as documented |
| Boundary / edge | File with 0 records | Clear message |
| Boundary / edge | Two imports at the same time | No mixture, no doubles |

## 5. Validation rules
- "Import successful" is no proof. Compare the stored records.
- Look at a file as text before opening it in a spreadsheet program. The program changes what it shows.
- Compare a PDF by its text and by its look.

**Failure classification:** lost, doubled or changed content: **Confirmed bug**. An unclear rule for error lines: **Question**. Different look in another program without lost content: **Observation**.

## 6. Dependencies
sqa-data-integrity-test (stored records), sqa-calculation-test (sums), sqa-language-test (documents in other languages), sqa-upload-security-test, sqa-notification-test (files by email), sqa-test-data-registry.

## 7. Output format
`artifacts/reports/file-processing-<YYYYMMDD>.md`:
```
| File / document | Case | Lines in | Records saved | Error lines | Difference | Status | Bug ID | Evidence |
```
**Evidence:** the input file, the output file unchanged, the comparison as text, and a screenshot of the document.
**Reporting:** state size, number of lines and format of each test file.

## 8. Limitations and safety
- Imported records stay. Use few lines, and mark them.
- No huge files to find out when the server gives up.
- Files with real customer data are not copied into the evidence.

## 9. Example
An import of 100 products with one wrong price in line 57. Rule: take the good lines.
- **Expected:** 99 saved, line 57 named with its reason.
- **Actual:** "100 imported", while 56 are stored. Everything after the error is missing.
- **Status:** Fail, confirmed bug. Input file and the query result are the evidence.

## 10. Quality criteria
- Each import was compared record by record with a file whose result was known.
- Every kind of document was opened and read, not only created.
- Every import has a repeat and an error case.
