# OFAC SDN List Validator App

## Business Requirements

This project is building a OFAC SDN List validator App. Key features:
- Create a python app that runs on console and implements the functionality as described below
- Download the latest SDN file from OFAC website in xml csv format from https://sanctionslistservice.ofac.treas.gov/api/PublicationPreview/exports/SDN.CSV
- Downloaded file is saved under 'Downloaded' folder in the root directory. if a file with same name already exists delete it and overwerite it with the downloaded file.
- Perform all Validations as listed in the Validations section below on the downloaded file.
- If all validations are successful, then move the file from 'Downloaded' folder to 'Processed' folder.
- if any validation fails, then move the file to 'Failed' folder and also create a log file 'errors.log' in same directoy with detailed descrition of the failed validation rule and the line number in the csv file which caused the failure in validation.
- At the end create a results.txt file in the 'Processed' folders with count of how many lines were processed.

## Limitations

For the MVP, This will be only a background process app, with no UI and can by invoked using comand line from shell (should support both in Windows and Mac)

## Validations
- Check for each row if all the columns have value and are not empty or null.
- If the column vaue is empty then replace it with a static 'NODATA' string.
- Check if any non-ascii or special characters and remove them.
- The last line of the file might by empty, or may contain a single invalid or special character, if such case is found delete the line and move the file in 'Processed' folder.

## Technical Decisions

- Use Python simple console app with print statements after key milestones like 'download complete', 'performing validations', 'validations complete' and 'file sucesssfully processed' OR 'file validation failed' messages.
- Test the application using appropriate testing framework like pytest and nesure all test cases pass before finalizing the application.


## Coding standards

1. Use latest versions of libraries and idiomatic approaches as of today
2. Keep it simple - NEVER over-engineer, ALWAYS simplify, NO unnecessary defensive programming. No extra features - focus on simplicity.
3. Be concise. Keep README minimal. IMPORTANT: no emojis ever
4. When hitting issues, always identify root cause before trying a fix. Do not guess. Prove with evidence, then fix the root cause.

## Working documentation

Create a README.md file with all necessary documentation on the structure of the program and its usage on command line.