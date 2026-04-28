-- Удаляем старые функции и процедуры
DROP FUNCTION IF EXISTS search_contacts(TEXT);
DROP FUNCTION IF EXISTS get_contacts_paginated(INT, INT);
DROP FUNCTION IF EXISTS search_contacts_all(TEXT);

DROP PROCEDURE IF EXISTS add_phone(VARCHAR, VARCHAR, VARCHAR);
DROP PROCEDURE IF EXISTS move_to_group(VARCHAR, VARCHAR);

-- ============================================
-- 1. Процедура добавления телефона
-- ============================================
CREATE OR REPLACE PROCEDURE add_phone(
    p_contact_name VARCHAR,
    p_phone VARCHAR,
    p_type VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_contact_id INT;
BEGIN
    SELECT id INTO v_contact_id
    FROM contacts
    WHERE name = p_contact_name;

    IF v_contact_id IS NULL THEN
        RAISE EXCEPTION 'Contact "%" not found', p_contact_name;
    END IF;

    INSERT INTO phones(contact_id, phone, type)
    VALUES (v_contact_id, p_phone, p_type);
END;
$$;

-- ============================================
-- 2. Процедура перемещения контакта в группу
-- ============================================
CREATE OR REPLACE PROCEDURE move_to_group(
    p_contact_name VARCHAR,
    p_group_name VARCHAR
)
LANGUAGE plpgsql
AS $$
DECLARE
    v_group_id INT;
    v_contact_id INT;
BEGIN
    -- Проверяем существует ли контакт
    SELECT id INTO v_contact_id
    FROM contacts
    WHERE name = p_contact_name;
    
    IF v_contact_id IS NULL THEN
        RAISE EXCEPTION 'Contact "%" not found', p_contact_name;
    END IF;
    
    -- Создаём группу если не существует
    INSERT INTO groups(name)
    VALUES (p_group_name)
    ON CONFLICT (name) DO NOTHING;

    -- Получаем ID группы
    SELECT id INTO v_group_id
    FROM groups
    WHERE name = p_group_name;

    -- Обновляем контакт
    UPDATE contacts
    SET group_id = v_group_id
    WHERE name = p_contact_name;
END;
$$;

-- ============================================
-- 3. Функция поиска контактов (расширенная)
-- Возвращает контакты с объединёнными телефонами
-- ============================================
CREATE OR REPLACE FUNCTION search_contacts(p_query TEXT)
RETURNS TABLE (
    name VARCHAR,
    surname VARCHAR,
    email VARCHAR,
    birthday DATE,
    group_name VARCHAR,
    phones TEXT
)
LANGUAGE sql
AS $$
    SELECT DISTINCT
        c.name,
        c.surname,
        c.email,
        c.birthday,
        g.name AS group_name,
        COALESCE(string_agg(DISTINCT p.phone || ' (' || p.type || ')', ', '), '') AS phones
    FROM contacts c
    LEFT JOIN groups g ON c.group_id = g.id
    LEFT JOIN phones p ON c.id = p.contact_id
    WHERE
        c.name ILIKE '%' || p_query || '%'
        OR c.surname ILIKE '%' || p_query || '%'
        OR c.email ILIKE '%' || p_query || '%'
        OR p.phone ILIKE '%' || p_query || '%'
        OR g.name ILIKE '%' || p_query || '%'
    GROUP BY c.id, c.name, c.surname, c.email, c.birthday, g.name
    ORDER BY c.name;
$$;

-- ============================================
-- 4. Функция пагинации с телефонами
-- ============================================
CREATE OR REPLACE FUNCTION get_contacts_paginated(
    p_limit INT,
    p_offset INT
)
RETURNS TABLE (
    id INT,
    name VARCHAR,
    surname VARCHAR,
    email VARCHAR,
    birthday DATE,
    group_name VARCHAR,
    phones TEXT
)
LANGUAGE sql
AS $$
    SELECT 
        c.id,
        c.name,
        c.surname,
        c.email,
        c.birthday,
        COALESCE(g.name, 'No group') AS group_name,
        COALESCE(string_agg(DISTINCT p.phone || ' (' || p.type || ')', ', '), '') AS phones
    FROM contacts c
    LEFT JOIN groups g ON c.group_id = g.id
    LEFT JOIN phones p ON c.id = p.contact_id
    GROUP BY c.id, c.name, c.surname, c.email, c.birthday, g.name
    ORDER BY c.id
    LIMIT p_limit 
    OFFSET p_offset;
$$;

-- ============================================
-- 5. Функция для поиска по email (простая)
-- ============================================
CREATE OR REPLACE FUNCTION search_by_email(p_email TEXT)
RETURNS TABLE (
    id INT,
    name VARCHAR,
    surname VARCHAR,
    email VARCHAR,
    birthday DATE,
    group_name VARCHAR
)
LANGUAGE sql
AS $$
    SELECT 
        c.id,
        c.name,
        c.surname,
        c.email,
        c.birthday,
        g.name AS group_name
    FROM contacts c
    LEFT JOIN groups g ON c.group_id = g.id
    WHERE c.email ILIKE '%' || p_email || '%'
    ORDER BY c.name;
$$;

-- ============================================
-- 6. Функция для фильтрации по группе
-- ============================================
CREATE OR REPLACE FUNCTION filter_by_group(p_group_name VARCHAR)
RETURNS TABLE (
    id INT,
    name VARCHAR,
    surname VARCHAR,
    email VARCHAR,
    birthday DATE,
    group_name VARCHAR,
    phones TEXT
)
LANGUAGE sql
AS $$
    SELECT 
        c.id,
        c.name,
        c.surname,
        c.email,
        c.birthday,
        g.name AS group_name,
        COALESCE(string_agg(DISTINCT p.phone || ' (' || p.type || ')', ', '), '') AS phones
    FROM contacts c
    JOIN groups g ON c.group_id = g.id
    LEFT JOIN phones p ON c.id = p.contact_id
    WHERE g.name ILIKE p_group_name
    GROUP BY c.id, c.name, c.surname, c.email, c.birthday, g.name
    ORDER BY c.name;
$$;

-- ============================================
-- 7. Функция для сортировки контактов
-- ============================================
CREATE OR REPLACE FUNCTION get_sorted_contacts(
    p_sort_by VARCHAR DEFAULT 'name'
)
RETURNS TABLE (
    id INT,
    name VARCHAR,
    surname VARCHAR,
    email VARCHAR,
    birthday DATE,
    group_name VARCHAR,
    date_added TIMESTAMP,
    phones TEXT
)
LANGUAGE plpgsql
AS $$
BEGIN
    IF p_sort_by = 'name' THEN
        RETURN QUERY EXECUTE '
            SELECT 
                c.id, c.name, c.surname, c.email, c.birthday, 
                g.name AS group_name, c.date_added,
                COALESCE(string_agg(DISTINCT p.phone || '' ('' || p.type || '')'', '', ''), '''') AS phones
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, c.name, c.surname, c.email, c.birthday, g.name, c.date_added
            ORDER BY c.name';
    ELSIF p_sort_by = 'birthday' THEN
        RETURN QUERY EXECUTE '
            SELECT 
                c.id, c.name, c.surname, c.email, c.birthday, 
                g.name AS group_name, c.date_added,
                COALESCE(string_agg(DISTINCT p.phone || '' ('' || p.type || '')'', '', ''), '''') AS phones
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, c.name, c.surname, c.email, c.birthday, g.name, c.date_added
            ORDER BY c.birthday NULLS LAST';
    ELSE
        RETURN QUERY EXECUTE '
            SELECT 
                c.id, c.name, c.surname, c.email, c.birthday, 
                g.name AS group_name, c.date_added,
                COALESCE(string_agg(DISTINCT p.phone || '' ('' || p.type || '')'', '', ''), '''') AS phones
            FROM contacts c
            LEFT JOIN groups g ON c.group_id = g.id
            LEFT JOIN phones p ON c.id = p.contact_id
            GROUP BY c.id, c.name, c.surname, c.email, c.birthday, g.name, c.date_added
            ORDER BY c.date_added';
    END IF;
END;
$$;

-- ============================================
-- 8. Вывод инфо о созданных объектах
-- ============================================
DO $$
BEGIN
    RAISE NOTICE '   All procedures and functions created successfully!';
    RAISE NOTICE '   - add_phone(contact_name, phone, type)';
    RAISE NOTICE '   - move_to_group(contact_name, group_name)';
    RAISE NOTICE '   - search_contacts(query)';
    RAISE NOTICE '   - get_contacts_paginated(limit, offset)';
    RAISE NOTICE '   - search_by_email(email)';
    RAISE NOTICE '   - filter_by_group(group_name)';
    RAISE NOTICE '   - get_sorted_contacts(sort_by)';
END;
$$;