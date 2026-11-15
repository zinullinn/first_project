CREATE OR REPLACE PROCEDURE add_phone(
    p_contact_name VARCHAR, p_phone VARCHAR, p_type VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE
    contact_key BIGINT;
BEGIN
    IF NULLIF(BTRIM(p_contact_name), '') IS NULL THEN
        RAISE EXCEPTION 'contact name is required';
    END IF;
    IF NULLIF(BTRIM(p_phone), '') IS NULL THEN
        RAISE EXCEPTION 'phone is required';
    END IF;
    IF LOWER(BTRIM(p_type)) NOT IN ('home', 'work', 'mobile') THEN
        RAISE EXCEPTION 'phone type must be home, work, or mobile';
    END IF;
    SELECT id INTO contact_key FROM contacts
    WHERE username = BTRIM(p_contact_name) ORDER BY id LIMIT 1;
    IF contact_key IS NULL THEN
        RAISE EXCEPTION 'contact not found: %', p_contact_name;
    END IF;
    INSERT INTO phones(contact_id, phone, type)
    VALUES (contact_key, BTRIM(p_phone), LOWER(BTRIM(p_type)))
    ON CONFLICT (contact_id, phone) DO UPDATE SET type = EXCLUDED.type;
END;
$$;

CREATE OR REPLACE PROCEDURE move_to_group(
    p_contact_name VARCHAR, p_group_name VARCHAR
)
LANGUAGE plpgsql AS $$
DECLARE
    contact_key BIGINT;
    target_group BIGINT;
BEGIN
    IF NULLIF(BTRIM(p_contact_name), '') IS NULL OR NULLIF(BTRIM(p_group_name), '') IS NULL THEN
        RAISE EXCEPTION 'contact name and group name are required';
    END IF;
    SELECT id INTO contact_key FROM contacts
    WHERE username = BTRIM(p_contact_name) ORDER BY id LIMIT 1;
    IF contact_key IS NULL THEN
        RAISE EXCEPTION 'contact not found: %', p_contact_name;
    END IF;
    INSERT INTO groups(name) VALUES (BTRIM(p_group_name))
    ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
    RETURNING id INTO target_group;
    UPDATE contacts SET group_id = target_group WHERE id = contact_key;
END;
$$;
