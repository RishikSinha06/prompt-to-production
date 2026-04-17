import argparse
import csv
import re
import os

# Strict Enforcements from agents.md and README.md
CATEGORIES = [
    'Pothole', 'Flooding', 'Streetlight', 'Waste', 'Noise', 
    'Road Damage', 'Heritage Damage', 'Heat Hazard', 'Drain Blockage', 'Other'
]
SEVERITY_KEYWORDS = [
    'injury', 'child', 'school', 'hospital', 'ambulance', 
    'fire', 'hazard', 'fell', 'collapse'
]

# Simple heuristic mapping for deterministic classification without LLM calls
CATEGORY_MAPPING = {
    'Pothole': ['pothole', 'crater'],
    'Flooding': ['flood', 'waterlog'],
    'Streetlight': ['streetlight', 'street light', 'dark', 'bulb', 'light'],
    'Waste': ['waste', 'trash', 'garbage', 'rubbish', 'dump'],
    'Noise': ['noise', 'loud', 'sound', 'music'],
    'Road Damage': ['road damage', 'crack', 'uneven', 'road'],
    'Heritage Damage': ['heritage', 'monument', 'statue', 'historical'],
    'Heat Hazard': ['heat', 'sun', 'hot', 'temperature'],
    'Drain Blockage': ['drain', 'blocked', 'sewer', 'clogged']
}

def classify_complaint(row: dict) -> dict:
    """
    Classify a single complaint row based strictly on agents.md rules.
    Returns: dict with keys: complaint_id, category, priority, reason, flag
    """
    description = str(row.get('description', '')).lower()
    complaint_id = row.get('complaint_id', '')
    
    # Error Handling for empty input
    if not description.strip():
        return {
            'complaint_id': complaint_id,
            'category': 'Other',
            'priority': 'Low',
            'reason': 'Input description was missing or invalid.',
            'flag': 'NEEDS_REVIEW'
        }

    # 1. Determine Priority (Enforcement 2)
    priority = 'Standard'
    matched_severity = []
    for keyword in SEVERITY_KEYWORDS:
        if re.search(r'\b' + re.escape(keyword) + r'\b', description):
            priority = 'Urgent'
            matched_severity.append(keyword)

    # 2. Determine Category (Enforcement 1)
    matched_categories = []
    reason_keywords = []
    
    for cat, keywords in CATEGORY_MAPPING.items():
        for kw in keywords:
            if re.search(r'\b' + re.escape(kw) + r'\b', description):
                matched_categories.append(cat)
                reason_keywords.append(kw)

    # Deduplicate matches
    matched_categories = list(set(matched_categories))
    
    # 3. Handle Ambiguity (Enforcement 4)
    flag = ''
    if len(matched_categories) == 1:
        category = matched_categories[0]
    else:
        # Ambiguous (multiple categories or none)
        category = 'Other'
        flag = 'NEEDS_REVIEW'

    # Adjust priority for trivial 'Other' cases if not urgent
    if category == 'Other' and priority == 'Standard' and not reason_keywords:
        priority = 'Low'

    # 4. Construct Reason (Enforcement 3)
    # Must be exactly one sentence citing specific words
    all_citations = list(set(reason_keywords + matched_severity))
    if all_citations:
        reason = f"This complaint was categorized based on the specific words: '{', '.join(all_citations)}'."
    else:
        reason = "The description lacked clear identifying keywords, requiring human context."

    return {
        'complaint_id': complaint_id,
        'category': category,
        'priority': priority,
        'reason': reason,
        'flag': flag
    }


def batch_classify(input_path: str, output_path: str):
    """
    Read input CSV, classify each row, write results CSV.
    Implements skills.md error handling for files and rows.
    """
    if not os.path.exists(input_path):
        print(f"Error: Input file '{input_path}' not found.")
        return

    results = []
    fieldnames = ['complaint_id', 'category', 'priority', 'reason', 'flag']

    try:
        with open(input_path, mode='r', encoding='utf-8') as infile:
            reader = csv.DictReader(infile)
            for row in reader:
                try:
                    result = classify_complaint(row)
                    results.append(result)
                except Exception as e:
                    # Skills.md error handling: catch row failure, flag it, continue
                    results.append({
                        'complaint_id': row.get('complaint_id', 'UNKNOWN'),
                        'category': 'Other',
                        'priority': 'Low',
                        'reason': f"Processing error: {str(e)}.",
                        'flag': 'NEEDS_REVIEW'
                    })
    except Exception as e:
        print(f"Error reading input file: {e}")
        return

    # Write output CSV
    try:
        with open(output_path, mode='w', encoding='utf-8', newline='') as outfile:
            writer = csv.DictWriter(outfile, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(results)
    except Exception as e:
        print(f"Error writing output file: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="UC-0A Complaint Classifier")
    parser.add_argument("--input",  required=True, help="Path to test_[city].csv")
    parser.add_argument("--output", required=True, help="Path to write results CSV")
    args = parser.parse_args()
    batch_classify(args.input, args.output)
    print(f"Done. Results written to {args.output}")
