# Templates

Each template is a JSON file that describes:
- `fields`: a mapping of field names to a list of regex patterns
- `validation`: optional rules for required fields, patterns, and min length

Example:
```json
{
  "fields": {
    "pan_number": ["\\b[A-Z]{5}\\d{4}[A-Z]\\b"]
  },
  "validation": {
    "required": ["pan_number"],
    "patterns": {
      "pan_number": ["[A-Z]{5}\\d{4}[A-Z]"]
    }
  }
}
```

Patterns are matched case-insensitively.
