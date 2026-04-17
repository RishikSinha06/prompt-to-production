skills:
  - name: classify_complaint
    description: Classifies a single raw citizen complaint text into a strict predefined category, assigns a priority level, and provides a cited justification.
    input: A single text string representing the citizen's complaint description.
    output: A structured record containing four fields — category (string), priority (string), reason (string), and flag (string).
    error_handling: If the input text is ambiguous and cannot be confidently classified, it assigns the most appropriate category (or 'Other') and sets the flag field to 'NEEDS_REVIEW'.

  - name: batch_classify
    description: Reads an input CSV file of citizen complaints, applies the classify_complaint skill to every row, and writes the results to an output CSV file.
    input: File path (string) to the input CSV file containing citizen complaints.
    output: File path (string) to the newly generated output CSV file containing the classification results.
    error_handling: If the input file is missing or unreadable, execution halts with a file error. If an individual row fails processing, it outputs a row with the flag 'NEEDS_REVIEW' and a generic reason to ensure the batch process completes without failing entirely.
