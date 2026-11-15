# TSIS 1 — Extended PhoneBook

This project extends the PostgreSQL PhoneBook from Practice 7 and Practice 8. It keeps the database pagination and search entry points while adding one-to-many phone numbers, email, birthdays, contact groups, JSON exchange, and extra PL/pgSQL routines.

## Setup

Create a PostgreSQL database (default `phonebook`), install the dependency, then initialize:

```sh
python -m pip install -r requirements.txt
python phonebook.py init
```

Connection values use `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, and `PGPASSWORD`. The defaults are `localhost:5432`, database `phonebook`, user `postgres`, and an empty password. Initialization is repeatable. When it finds the Practice 7/8 single `contacts.phone` column, it copies each value into `phones` as a `mobile` number and removes the old column.

## Console commands

```sh
python phonebook.py add "Alice Johnson" "+1-555-0101" --type mobile --email alice@gmail.com --birthday 1998-04-12 --group Family
python phonebook.py add-phone "Alice Johnson" "+1-555-0199" --type work
python phonebook.py move-group "Alice Johnson" Work
python phonebook.py list --group Work --sort birthday
python phonebook.py list --email gmail --sort date
python phonebook.py search gmail
python phonebook.py browse --size 10
python phonebook.py export-json contacts.json
python phonebook.py import-json contacts.json
python phonebook.py import-csv contacts.csv
```

`list` supports `--group`, partial `--email`, and `--sort name|birthday|date`. `browse` calls `get_contacts_page(limit, offset)` in the database and accepts `next`, `prev`, or `quit` interactively. `search` calls `search_contacts(query)`, which matches contact names, email addresses, and every phone number. JSON duplicate names prompt for skip or overwrite; overwrite replaces contact fields and the phone list. CSV supports `username`, `phone`, and optional `phone_type`, `email`, `birthday`, and `group` columns. Repeated CSV rows for a username add phone numbers to that contact.

Phone types are `home`, `work`, and `mobile`. Dates use ISO format (`YYYY-MM-DD`).

## Database objects

- `contacts`: contact details and creation date, with a group foreign key.
- `groups`: category names, initially seeded with Family, Work, Friend, and Other.
- `phones`: typed phone numbers with cascading contact deletion.
- `add_phone(name, phone, type)` and `move_to_group(name, group)` procedures.
- `search_contacts(query)` and the Practice 8 compatible `get_contacts_page(limit, offset)` function.
