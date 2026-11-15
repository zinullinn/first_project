DROP FUNCTION IF EXISTS search_contacts(TEXT);
CREATE FUNCTION search_contacts(p_query TEXT)
RETURNS TABLE(id BIGINT, username TEXT, email VARCHAR, birthday DATE, group_name VARCHAR, phones JSONB)
LANGUAGE sql STABLE AS $$
    SELECT c.id, c.username, c.email, c.birthday, g.name,
           COALESCE(jsonb_agg(jsonb_build_object('phone', p.phone, 'type', p.type)
                              ORDER BY p.id) FILTER (WHERE p.id IS NOT NULL), '[]'::jsonb)
    FROM contacts c
    LEFT JOIN groups g ON g.id = c.group_id
    LEFT JOIN phones p ON p.contact_id = c.id
    WHERE COALESCE(p_query, '') = ''
       OR c.username ILIKE '%' || p_query || '%'
       OR c.email ILIKE '%' || p_query || '%'
       OR EXISTS (SELECT 1 FROM phones px WHERE px.contact_id = c.id
                  AND px.phone ILIKE '%' || p_query || '%')
    GROUP BY c.id, c.username, c.email, c.birthday, g.name
    ORDER BY c.username, c.id
$$;

DROP FUNCTION IF EXISTS get_contacts_page(INTEGER, INTEGER);
CREATE FUNCTION get_contacts_page(p_limit INTEGER, p_offset INTEGER)
RETURNS TABLE(id BIGINT, username TEXT, email VARCHAR, birthday DATE, group_name VARCHAR, phones JSONB)
LANGUAGE plpgsql STABLE AS $$
BEGIN
    IF p_limit IS NULL OR p_limit < 1 OR p_limit > 500 THEN
        RAISE EXCEPTION 'limit must be between 1 and 500';
    END IF;
    IF p_offset IS NULL OR p_offset < 0 THEN
        RAISE EXCEPTION 'offset must be zero or greater';
    END IF;
    RETURN QUERY
        SELECT c.id, c.username, c.email, c.birthday, g.name,
               COALESCE(jsonb_agg(jsonb_build_object('phone', p.phone, 'type', p.type)
                                  ORDER BY p.id) FILTER (WHERE p.id IS NOT NULL), '[]'::jsonb)
        FROM contacts c
        LEFT JOIN groups g ON g.id = c.group_id
        LEFT JOIN phones p ON p.contact_id = c.id
        GROUP BY c.id, c.username, c.email, c.birthday, g.name
        ORDER BY c.username, c.id
        LIMIT p_limit OFFSET p_offset;
END;
$$;
