-- Функция расчета статистики зарплат по городу и навыку.
-- NULL-параметр означает "без фильтра" (все города / все навыки).

CREATE OR REPLACE FUNCTION get_salary_stats(
    p_city_id  BIGINT DEFAULT NULL,
    p_skill_id BIGINT DEFAULT NULL
)
RETURNS TABLE (
    vacancies_count BIGINT,
    avg_salary      NUMERIC(12, 2),
    min_salary      INTEGER,
    max_salary      INTEGER,
    median_salary   NUMERIC(12, 2)
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*)::BIGINT                                   AS vacancies_count,
        ROUND(AVG((v.salary_from + v.salary_to) / 2), 2)   AS avg_salary,
        MIN(v.salary_from)                                 AS min_salary,
        MAX(v.salary_to)                                   AS max_salary,
        ROUND(percentile_cont(0.5) WITHIN GROUP
            (ORDER BY (v.salary_from + v.salary_to) / 2)::NUMERIC, 2) AS median_salary
    FROM vacancies v
    WHERE (p_city_id IS NULL OR v.city_id = p_city_id)
      AND (p_skill_id IS NULL OR EXISTS (
              SELECT 1
              FROM vacancy_skills vs
              WHERE vs.vacancy_id = v.id
                AND vs.skill_id = p_skill_id));
END;
$$;
