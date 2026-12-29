# Personal data and privacy

All data in EVABOT is synthetic. This project was built with common privacy principles in mind. It has not had a legal review, and this document does not claim that it complies with any law.

## 1. What data is stored

| Data | Type | Who can see it through the API |
|---|---|---|
| Name, email, department, job title | Personal | Reader and admin |
| Manager's name | Personal | Reader and admin |
| Salary | Sensitive | Nobody. The admin can set it, but no endpoint returns it |
| Gender | Sensitive | Nobody. No endpoint uses it |
| Holidays and policies | Not personal | Reader and admin |

## 2. Principles and how the project follows them

| Principle | What the project does | Where |
|---|---|---|
| Show only what is needed | The profile has a fixed list of fields, without salary and gender | `app/models.py` |
| Limit access | Two keys: one can read and write, one can only read | `app/security.py` |
| Keep data correct | Emails, salaries and IDs are checked before saving | `app/models.py` |
| Correct or delete data | The admin can update or delete an employee | `app/main.py` |
| Keep secrets safe | Passwords and keys are in `.env`, not in the repository | `.gitignore` |
| Keep a record | Employee changes and refused requests are logged | `app/main.py`, `app/security.py` |

The logs contain employee IDs. They don't contain names, emails, salaries, keys or passwords.

## 3. What is missing before real data could be used

| Gap | What is needed |
|---|---|
| The key doesn't show which person is calling | A login for each person, so that they see only their own profile |
| Logs show what changed, but not who changed it | An audit table with the person, the time and the change |
| The app connects to the database as a superuser | A database user with only the rights the app needs |
| No rule for how long data is kept | A retention period, and a job that deletes old data |
| Traffic is not encrypted | HTTPS in front of the API |
| Data on the disk is not encrypted | Disk encryption and protected backups |
| No legal review | A review for each country where employees work |