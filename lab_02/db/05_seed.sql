-- Тестовые данные стенда ЛР2.
-- Фиксированные id (900xxx) + OVERRIDING SYSTEM VALUE + ON CONFLICT DO NOTHING:
-- скрипт идемпотентен, его можно применять повторно (db/reset_db.sh делает это).

-- Справочники: города и навыки (читаются всеми тестами, не чистятся).
INSERT INTO cities (id, name, region, population)
    OVERRIDING SYSTEM VALUE
VALUES (900001, 'Москва', 'Москва', 13000000),
       (900002, 'Санкт-Петербург', 'Санкт-Петербург', 5600000)
ON CONFLICT (id) DO NOTHING;

INSERT INTO skills (id, name)
    OVERRIDING SYSTEM VALUE
VALUES (900001, 'Python'),
       (900002, 'SQL'),
       (900003, 'Docker')
ON CONFLICT (id) DO NOTHING;

-- E2E-данные: работодатель с известным паролем (employer12345) и вакансия.
INSERT INTO users (id, email, password_hash, full_name, role)
    OVERRIDING SYSTEM VALUE
VALUES (900001, 'e2e-employer@lab2.io',
        '100000$fa52c6852445b064bcf07c71a267a42c$3293ab696492dfad175b41c7e8a2ed5681deed86067df60b02e0cab0e3272a10',
        'E2E Работодатель', 'employer')
ON CONFLICT (id) DO UPDATE SET
    email = EXCLUDED.email,
    password_hash = EXCLUDED.password_hash,
    full_name = EXCLUDED.full_name,
    role = EXCLUDED.role;

INSERT INTO employers (id, user_id, name, city_id, description)
    OVERRIDING SYSTEM VALUE
VALUES (900001, 900001, 'E2E Компания', 900001, 'Тестовый работодатель стенда')
ON CONFLICT (id) DO UPDATE SET
    user_id = EXCLUDED.user_id,
    name = EXCLUDED.name,
    city_id = EXCLUDED.city_id,
    description = EXCLUDED.description;

INSERT INTO vacancies (id, employer_id, city_id, title, description,
                       salary_from, salary_to, employment_type,
                       experience_required)
    OVERRIDING SYSTEM VALUE
VALUES (900001, 900001, 900001, 'E2E Backend-разработчик',
        'Вакансия для сквозного сценария',
        150000, 250000, 'full', 2)
ON CONFLICT (id) DO UPDATE SET
    employer_id = EXCLUDED.employer_id,
    city_id = EXCLUDED.city_id,
    title = EXCLUDED.title,
    description = EXCLUDED.description,
    salary_from = EXCLUDED.salary_from,
    salary_to = EXCLUDED.salary_to,
    employment_type = EXCLUDED.employment_type,
    experience_required = EXCLUDED.experience_required;

INSERT INTO vacancy_skills (vacancy_id, skill_id)
VALUES (900001, 900001), (900001, 900002)
ON CONFLICT DO NOTHING;
