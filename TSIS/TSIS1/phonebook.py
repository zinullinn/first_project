"""Extended PhoneBook console for PostgreSQL (TSIS 1)."""

import argparse
import csv
import json
from datetime import date

import psycopg2

from connect import connect, initialize_database

PHONE_TYPES = {"home", "work", "mobile"}
SORT_COLUMNS = {"name": "c.username", "birthday": "c.birthday NULLS LAST", "date": "c.created_at"}


def _group_id(cursor, name):
    if not name:
        return None
    cursor.execute(
        "INSERT INTO groups(name) VALUES (%s) ON CONFLICT (name) DO UPDATE "
        "SET name = EXCLUDED.name RETURNING id",
        (name.strip(),),
    )
    return cursor.fetchone()[0]


def add_contact(username, phone, phone_type="mobile", email=None, birthday=None, group=None):
    if not username.strip() or not phone.strip():
        raise ValueError("Name and phone are required")
    if phone_type not in PHONE_TYPES:
        raise ValueError("Phone type must be home, work, or mobile")
    birthday_value = date.fromisoformat(birthday) if birthday else None
    with connect() as connection, connection.cursor() as cursor:
        group_id = _group_id(cursor, group)
        cursor.execute(
            "INSERT INTO contacts(username, email, birthday, group_id) VALUES (%s, %s, %s, %s) RETURNING id",
            (username.strip(), email or None, birthday_value, group_id),
        )
        contact_id = cursor.fetchone()[0]
        cursor.execute("INSERT INTO phones(contact_id, phone, type) VALUES (%s, %s, %s)",
                       (contact_id, phone.strip(), phone_type))
        return contact_id


def _records(query="", group=None, email=None, sort="name"):
    order = SORT_COLUMNS[sort]
    with connect() as connection, connection.cursor() as cursor:
        cursor.execute(
            """SELECT c.id, c.username, c.email, c.birthday, g.name,
                      COALESCE(jsonb_agg(jsonb_build_object('phone', p.phone, 'type', p.type)
                                         ORDER BY p.id) FILTER (WHERE p.id IS NOT NULL), '[]'::jsonb)
               FROM contacts c LEFT JOIN groups g ON g.id=c.group_id
               LEFT JOIN phones p ON p.contact_id=c.id
               WHERE (%s IS NULL OR g.name ILIKE %s)
                 AND (%s IS NULL OR c.email ILIKE %s)
                 AND (%s IS NULL OR c.username ILIKE %s OR c.email ILIKE %s OR EXISTS
                      (SELECT 1 FROM phones px WHERE px.contact_id=c.id AND px.phone ILIKE %s))
               GROUP BY c.id, c.username, c.email, c.birthday, g.name
               ORDER BY """ + order + ", c.id",
            (group, group, email, f"%{email}%" if email else None,
             query, f"%{query}%" if query else None, f"%{query}%" if query else None,
             f"%{query}%" if query else None),
        )
        return cursor.fetchall()


def _print_records(rows):
    if not rows:
        print("No contacts found.")
        return
    for contact_id, name, email, birthday, group_name, phones in rows:
        formatted_phones = ", ".join(f"{p['phone']} ({p['type']})" for p in phones) or "-"
        print(f"{contact_id}\t{name}\t{formatted_phones}\t{email or '-'}\t{birthday or '-'}\t{group_name or '-'}")


def _page(limit, offset):
    with connect() as connection, connection.cursor() as cursor:
        cursor.execute("SELECT * FROM get_contacts_page(%s, %s)", (limit, offset))
        return cursor.fetchall()


def browse(size):
    if size < 1 or size > 500:
        raise ValueError("Page size must be between 1 and 500")
    offset = 0
    while True:
        rows = _page(size, offset)
        print(f"\nPage {offset // size + 1}")
        _print_records(rows)
        action = input("Next, prev, or quit [n/p/q]: ").strip().lower()
        if action in {"q", "quit"}:
            return
        if action in {"n", "next"}:
            if rows:
                offset += size
        elif action in {"p", "prev", "previous"}:
            offset = max(0, offset - size)
        else:
            print("Choose next, prev, or quit.")


def export_json(path):
    rows = _records(sort="name")
    payload = [
        {"username": r[1], "email": r[2], "birthday": r[3].isoformat() if r[3] else None,
         "group": r[4], "phones": r[5]}
        for r in rows
    ]
    with open(path, "w", encoding="utf-8") as output:
        json.dump(payload, output, ensure_ascii=False, indent=2)
    return len(payload)


def import_json(path):
    with open(path, encoding="utf-8") as source:
        records = json.load(source)
    if not isinstance(records, list):
        raise ValueError("JSON must contain an array of contact objects")
    inserted = skipped = overwritten = 0
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict) or not isinstance(record.get("username"), str):
            raise ValueError(f"JSON item {index} must include a username")
        phones = record.get("phones", [])
        if not isinstance(phones, list) or any(
            not isinstance(p, dict) or not p.get("phone") or p.get("type", "mobile") not in PHONE_TYPES
            for p in phones
        ):
            raise ValueError(f"JSON item {index}: phones must contain phone and valid type")
        with connect() as connection, connection.cursor() as cursor:
            cursor.execute("SELECT id FROM contacts WHERE username=%s ORDER BY id LIMIT 1", (record["username"],))
            existing = cursor.fetchone()
            overwrite = False
            if existing:
                choice = input(f"{record['username']} already exists. Skip or overwrite? [s/o]: ").strip().lower()
                if choice not in {"o", "overwrite"}:
                    skipped += 1
                    continue
                overwrite = True
                contact_id = existing[0]
            group_id = _group_id(cursor, record.get("group"))
            birthday = date.fromisoformat(record["birthday"]) if record.get("birthday") else None
            if overwrite:
                cursor.execute("UPDATE contacts SET email=%s, birthday=%s, group_id=%s WHERE id=%s",
                               (record.get("email"), birthday, group_id, contact_id))
                cursor.execute("DELETE FROM phones WHERE contact_id=%s", (contact_id,))
                overwritten += 1
            else:
                cursor.execute("INSERT INTO contacts(username,email,birthday,group_id) VALUES (%s,%s,%s,%s) RETURNING id",
                               (record["username"].strip(), record.get("email"), birthday, group_id))
                contact_id = cursor.fetchone()[0]
                inserted += 1
            for phone in phones:
                cursor.execute("INSERT INTO phones(contact_id,phone,type) VALUES (%s,%s,%s) ON CONFLICT (contact_id,phone) DO UPDATE SET type=EXCLUDED.type",
                               (contact_id, phone["phone"], phone.get("type", "mobile")))
    return inserted, overwritten, skipped


def import_csv(path):
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        required = {"username", "phone"}
        headers = {name.strip().lower(): name for name in (reader.fieldnames or [])}
        if not required.issubset(headers):
            raise ValueError("CSV must have username and phone headers")
        count = 0
        for line, row in enumerate(reader, start=2):
            username = (row.get(headers["username"]) or "").strip()
            phone = (row.get(headers["phone"]) or "").strip()
            if not username or not phone:
                raise ValueError(f"CSV line {line}: username and phone are required")
            kind = (row.get(headers.get("phone_type", "")) or "mobile").strip().lower()
            if kind not in PHONE_TYPES:
                raise ValueError(f"CSV line {line}: invalid phone_type")
            email = (row.get(headers.get("email", "")) or "").strip() or None
            birthday = (row.get(headers.get("birthday", "")) or "").strip() or None
            if birthday:
                date.fromisoformat(birthday)
            group = (row.get(headers.get("group", "")) or "").strip() or None
            with connect() as connection, connection.cursor() as cursor:
                cursor.execute("SELECT id FROM contacts WHERE username=%s ORDER BY id LIMIT 1", (username,))
                match = cursor.fetchone()
                group_id = _group_id(cursor, group)
                if match:
                    contact_id = match[0]
                    cursor.execute("UPDATE contacts SET email=COALESCE(%s,email), birthday=COALESCE(%s,birthday), group_id=COALESCE(%s,group_id) WHERE id=%s",
                                   (email, date.fromisoformat(birthday) if birthday else None, group_id, contact_id))
                else:
                    cursor.execute("INSERT INTO contacts(username,email,birthday,group_id) VALUES (%s,%s,%s,%s) RETURNING id",
                                   (username, email, date.fromisoformat(birthday) if birthday else None, group_id))
                    contact_id = cursor.fetchone()[0]
                cursor.execute("INSERT INTO phones(contact_id,phone,type) VALUES (%s,%s,%s) ON CONFLICT (contact_id,phone) DO UPDATE SET type=EXCLUDED.type",
                               (contact_id, phone, kind))
                count += 1
    return count


def build_parser():
    parser = argparse.ArgumentParser(description="Extended PostgreSQL PhoneBook")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("init", help="create or migrate schema and install SQL routines")
    add = commands.add_parser("add", help="add a contact and first phone")
    add.add_argument("username"); add.add_argument("phone")
    add.add_argument("--type", choices=sorted(PHONE_TYPES), default="mobile")
    add.add_argument("--email"); add.add_argument("--birthday"); add.add_argument("--group")
    listing = commands.add_parser("list", help="filter and sort contacts")
    listing.add_argument("--group"); listing.add_argument("--email"); listing.add_argument("--sort", choices=sorted(SORT_COLUMNS), default="name")
    search = commands.add_parser("search", help="search name, email, or any phone via SQL function")
    search.add_argument("query")
    page = commands.add_parser("browse", help="navigate the database pagination function")
    page.add_argument("--size", type=int, default=10)
    exp = commands.add_parser("export-json"); exp.add_argument("file")
    imp = commands.add_parser("import-json"); imp.add_argument("file")
    csv_cmd = commands.add_parser("import-csv"); csv_cmd.add_argument("file")
    phone = commands.add_parser("add-phone"); phone.add_argument("name"); phone.add_argument("phone"); phone.add_argument("--type", choices=sorted(PHONE_TYPES), required=True)
    move = commands.add_parser("move-group"); move.add_argument("name"); move.add_argument("group")
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        initialize_database()
        if args.command == "init": print("Schema and database routines are ready.")
        elif args.command == "add": print(f"Added contact {add_contact(args.username,args.phone,args.type,args.email,args.birthday,args.group)}.")
        elif args.command == "list": _print_records(_records(group=args.group,email=args.email,sort=args.sort))
        elif args.command == "search":
            with connect() as connection, connection.cursor() as cursor:
                cursor.execute("SELECT * FROM search_contacts(%s)", (args.query,)); _print_records(cursor.fetchall())
        elif args.command == "browse": browse(args.size)
        elif args.command == "export-json": print(f"Exported {export_json(args.file)} contact(s).")
        elif args.command == "import-json":
            inserted, overwritten, skipped = import_json(args.file)
            print(f"Inserted {inserted}; overwritten {overwritten}; skipped {skipped}.")
        elif args.command == "import-csv": print(f"Imported {import_csv(args.file)} row(s).")
        elif args.command == "add-phone":
            with connect() as connection, connection.cursor() as cursor: cursor.execute("CALL add_phone(%s,%s,%s)", (args.name,args.phone,args.type))
            print("Phone added.")
        elif args.command == "move-group":
            with connect() as connection, connection.cursor() as cursor: cursor.execute("CALL move_to_group(%s,%s)", (args.name,args.group))
            print("Contact moved.")
    except (OSError, ValueError, json.JSONDecodeError, psycopg2.Error) as error:
        raise SystemExit(f"Error: {error}") from error


if __name__ == "__main__":
    main()
