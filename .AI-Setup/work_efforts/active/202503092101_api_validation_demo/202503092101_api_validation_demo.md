---
title: "API Validation Demo"
status: "active" # options: active, paused, completed
priority: "medium" # options: low, medium, high, critical
assignee: "self"
created: "2025-03-09 21:01" # YYYY-MM-DD HH:mm
last_updated: "2025-03-09 21:25" # YYYY-MM-DD HH:mm
due_date: "2025-03-09" # YYYY-MM-DD
tags: [documentation, testing, demo]
---

# API Validation Demo

## 🚩 Objectives
- Create a step-by-step demo that demonstrates how to use the scripts in the public-apis repository to validate a new API entry
- Document the validation process for contributors who want to add new APIs
- Test the validation scripts on a sample API entry to ensure they work correctly

## 🛠 Tasks
- [x] Examine the scripts folder structure and understand the validation process
- [x] Create a sample API entry for testing
- [ ] Run the format validation script on the sample entry
- [ ] Run the link validation script on the sample entry
- [ ] Document the complete validation workflow
- [ ] Create a helper script that automates the validation process (optional)

## 📝 Notes
- The public-apis repository has validation scripts located in the `/scripts` directory
- These scripts check the format and links of API entries in the README.md file
- We need to understand how to use these scripts to validate new API entries
- Reference: `/scripts/README.md` for documentation on validation scripts

### Understanding the Validation Process

The validation process for new API entries consists of two main checks:

1. **Format Validation** (`scripts/validate/format.py`):
   - Checks if the API entry follows the correct format (API title, description, auth type, HTTPS support, CORS support)
   - Validates that entries are in alphabetical order within their category
   - Ensures descriptions don't exceed 100 characters
   - Verifies auth types are one of: `apiKey`, `OAuth`, `X-Mashape-Key`, `User-Agent`, or `No`
   - Confirms HTTPS values are either `Yes` or `No`
   - Checks CORS values are one of: `Yes`, `No`, or `Unknown`

2. **Link Validation** (`scripts/validate/links.py`):
   - Validates that all links in the README are working
   - Checks for duplicate links
   - Can be run with `-odlc` option to only check for duplicate links without validating if they work

The GitHub pull request validation process (`scripts/github_pull_request.sh`) automatically runs these validations on PR submissions.

### Sample API Entries

We've created multiple sample API entries to test the validation process:

1. **Correctly Formatted API Entry** (`sample_readme_correct.md`):
   - A simple, valid API entry that should pass all validation checks

2. **API Entry with Errors** (`sample_readme_with_errors.md`):
   - Contains intentional errors to test validation failure cases:
     - Description exceeds 100 characters
     - Invalid auth type
     - Invalid HTTPS value
     - Invalid CORS value
     - Entries not in alphabetical order

### Code Conductor Folder Structure Improvement

We've also identified an improvement for the Code Conductor tool: creating a dedicated folder for each work effort instead of just a single markdown file. This allows better organization of related files.

A complete modification plan is in the `mod_plan.md` file.

## 🐞 Issues Encountered
- The format validation script is quite strict and can be difficult to get right on the first try
- The validation process could benefit from better error messages and guidance

## ✅ Outcomes & Results
- A clear, documented process for validating new API entries
- Sample test cases and expected outcomes
- A plan for improving the Code Conductor tool's work effort organization

## 📌 Linked Items
- [CONTRIBUTING.md](https://github.com/public-apis/public-apis/blob/master/CONTRIBUTING.md)
- [scripts/README.md](https://github.com/public-apis/public-apis/blob/master/scripts/README.md)

## 📅 Timeline & Progress
- **Started**: 2025-03-09 21:01
- **Updated**: 2025-03-09 21:25
- **Target Completion**: 2025-03-09
