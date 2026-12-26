-- Схема базы данных для анализа зарплат на российском рынке труда

CREATE TABLE cities (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    region      VARCHAR(100) NOT NULL,
    population  INTEGER      NOT NULL CHECK (population > 0)
);

CREATE TABLE users (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    email         VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name     VARCHAR(255) NOT NULL,
    role          VARCHAR(20)  NOT NULL CHECK (role IN ('candidate', 'employer', 'analyst', 'admin')),
    registered_at TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE employers (
    id          BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id     BIGINT       NOT NULL UNIQUE REFERENCES users (id) ON DELETE CASCADE,
    name        VARCHAR(255) NOT NULL,
    city_id     BIGINT       NOT NULL REFERENCES cities (id),
    description TEXT
);

CREATE TABLE candidates (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    user_id    BIGINT      NOT NULL UNIQUE REFERENCES users (id) ON DELETE CASCADE,
    birth_date DATE        NOT NULL CHECK (birth_date <= current_date - INTERVAL '14 years'),
    gender     VARCHAR(10) NOT NULL CHECK (gender IN ('male', 'female'))
);

CREATE TABLE skills (
    id   BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name VARCHAR(120) NOT NULL UNIQUE
);

CREATE TABLE resumes (
    id               BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    candidate_id     BIGINT       NOT NULL REFERENCES candidates (id) ON DELETE CASCADE,
    city_id          BIGINT       NOT NULL REFERENCES cities (id),
    title            VARCHAR(255) NOT NULL,
    desired_salary   INTEGER      NOT NULL CHECK (desired_salary > 0),
    experience_years SMALLINT     NOT NULL CHECK (experience_years BETWEEN 0 AND 60),
    published_at     TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE vacancies (
    id                  BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    employer_id         BIGINT       NOT NULL REFERENCES employers (id) ON DELETE CASCADE,
    city_id             BIGINT       NOT NULL REFERENCES cities (id),
    title               VARCHAR(255) NOT NULL,
    description         TEXT,
    salary_from         INTEGER      NOT NULL,
    salary_to           INTEGER      NOT NULL,
    employment_type     VARCHAR(20)  NOT NULL CHECK (employment_type IN ('full', 'part', 'remote', 'shift', 'internship')),
    experience_required SMALLINT     NOT NULL CHECK (experience_required BETWEEN 0 AND 30),
    published_at        TIMESTAMPTZ  NOT NULL DEFAULT now()
);

CREATE TABLE vacancy_skills (
    vacancy_id BIGINT NOT NULL REFERENCES vacancies (id) ON DELETE CASCADE,
    skill_id   BIGINT NOT NULL REFERENCES skills (id),
    PRIMARY KEY (vacancy_id, skill_id)
);

CREATE TABLE resume_skills (
    resume_id BIGINT NOT NULL REFERENCES resumes (id) ON DELETE CASCADE,
    skill_id  BIGINT NOT NULL REFERENCES skills (id),
    PRIMARY KEY (resume_id, skill_id)
);

CREATE TABLE responses (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    vacancy_id   BIGINT      NOT NULL REFERENCES vacancies (id) ON DELETE CASCADE,
    resume_id    BIGINT      NOT NULL REFERENCES resumes (id) ON DELETE CASCADE,
    status       VARCHAR(20) NOT NULL CHECK (status IN ('sent', 'viewed', 'invited', 'rejected')) DEFAULT 'sent',
    responded_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE (vacancy_id, resume_id)
);
