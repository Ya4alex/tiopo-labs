-- Ролевая модель базы данных.
-- Иерархия наследования: guest < candidate/employer, analyst, admin.
-- Для столбцов GENERATED ALWAYS AS IDENTITY гранты на последовательности
-- не требуются (генерация значений выполняется с правами владельца таблицы).

CREATE ROLE role_guest NOLOGIN;
CREATE ROLE role_candidate NOLOGIN;
CREATE ROLE role_employer NOLOGIN;
CREATE ROLE role_analyst NOLOGIN;
CREATE ROLE role_admin NOLOGIN;

-- По умолчанию EXECUTE на функции выдано PUBLIC -- сужаем до аналитика и администратора
REVOKE EXECUTE ON FUNCTION get_salary_stats(BIGINT, BIGINT) FROM PUBLIC;

-- Гость: просмотр открытых данных (вакансии, справочники, работодатели)
GRANT SELECT ON cities, skills, employers, vacancies, vacancy_skills
    TO role_guest;

-- Соискатель: права гостя + управление своими резюме и откликами
GRANT role_guest TO role_candidate;
GRANT SELECT, INSERT, UPDATE, DELETE ON resumes, resume_skills TO role_candidate;
GRANT SELECT, INSERT ON responses TO role_candidate;

-- Работодатель: права гостя + управление вакансиями, просмотр резюме, смена статуса откликов
GRANT role_guest TO role_employer;
GRANT INSERT, UPDATE, DELETE ON vacancies, vacancy_skills TO role_employer;
GRANT SELECT ON resumes, resume_skills TO role_employer;
GRANT SELECT, UPDATE (status) ON responses TO role_employer;

-- Аналитик: чтение всех данных + вызов статистической функции
GRANT SELECT ON ALL TABLES IN SCHEMA public TO role_analyst;
GRANT EXECUTE ON FUNCTION get_salary_stats(BIGINT, BIGINT) TO role_analyst;

-- Администратор: полный доступ
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO role_admin;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO role_admin;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO role_admin;

-- Прикладные учетные записи (логины), сопоставленные ролям
CREATE ROLE app_guest     LOGIN PASSWORD 'guest_pwd'     IN ROLE role_guest;
CREATE ROLE app_candidate LOGIN PASSWORD 'candidate_pwd' IN ROLE role_candidate;
CREATE ROLE app_employer  LOGIN PASSWORD 'employer_pwd'  IN ROLE role_employer;
CREATE ROLE app_analyst   LOGIN PASSWORD 'analyst_pwd'   IN ROLE role_analyst;
CREATE ROLE app_admin     LOGIN PASSWORD 'admin_pwd'     IN ROLE role_admin;
