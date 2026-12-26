-- Триггер контроля корректности зарплатной вилки вакансии.

CREATE OR REPLACE FUNCTION check_salary_range()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    IF NEW.salary_from <= 0 OR NEW.salary_to <= 0 THEN
        RAISE EXCEPTION 'Зарплатные значения должны быть положительными: from=%, to=%',
            NEW.salary_from, NEW.salary_to;
    END IF;

    IF NEW.salary_from > NEW.salary_to THEN
        RAISE EXCEPTION 'Нижняя граница зарплаты превышает верхнюю: from=%, to=%',
            NEW.salary_from, NEW.salary_to;
    END IF;

    RETURN NEW;
END;
$$;

CREATE TRIGGER trg_vacancies_salary_range
    BEFORE INSERT OR UPDATE OF salary_from, salary_to
    ON vacancies
    FOR EACH ROW
    EXECUTE FUNCTION check_salary_range();
