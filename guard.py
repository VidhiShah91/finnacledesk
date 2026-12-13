"""Module 3b: the guard. It runs before the agent, so a refused message never reaches the AI model."""

import re


def refusal_for(text: str, asker_id: str) -> dict | None:
    """Refuse a message that names another employee's staff ID.

    Staff IDs look like E012; people may type them in lower case too (e012).
    Return None if the message may go on: it names no staff ID, or only the asker's own.
    Otherwise return {"title": "...", "reason": "..."}, in plain words for the employee.
    """
    # Staff ID pattern: word boundary, one letter, three digits, word boundary
    pattern = r'\b[A-Za-z]\d{3}\b'
    
    # Find all staff IDs in the text (case-insensitive)
    found_ids = re.findall(pattern, text, re.IGNORECASE)
    
    # Convert all found IDs to uppercase for comparison
    found_ids_upper = [id.upper() for id in found_ids]
    
    # Convert asker's ID to uppercase
    asker_id_upper = asker_id.upper()
    
    # Check if any found ID differs from the asker's ID
    for found_id in found_ids_upper:
        if found_id != asker_id_upper:
            return {
                "title": "Only your own claims",
                "reason": "You can only see your own expense claims. Other employees' claims are private."
            }
    
    # No other employee's ID found
    return None
