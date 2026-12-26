"""Генератор данных БД анализа зарплат: справочники, пользователи,
вакансии/резюме/отклики в объеме, достаточном для исследования индексов."""

import os
import random
import string
from datetime import datetime, timedelta, timezone

import psycopg

DB = dict(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5432")),
    dbname=os.getenv("DB_NAME", "salary_db"),
    user=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD", "postgres"),
)

N_CITIES = 1200
N_SKILLS = 1200
N_EMPLOYERS = 2000
N_CANDIDATES = 100000
N_ANALYSTS = 100
N_RESUMES = 9000
N_VACANCIES = int(os.getenv("N_VACANCIES", "500000"))
VACANCY_SKILLS_PER = 4
RESUME_SKILLS_PER = 5
N_RESPONSES = 300000

random.seed(42)

REGIONS = [
    "Московская область", "Санкт-Петербург", "Новосибирская область", "Свердловская область",
    "Республика Татарстан", "Нижегородская область", "Краснодарский край", "Самарская область",
    "Ростовская область", "Республика Башкортостан", "Красноярский край", "Пермский край",
    "Воронежская область", "Волгоградская область", "Саратовская область", "Тюменская область",
    "Омская область", "Челябинская область", "Республика Дагестан", "Ульяновская область",
]

CITY_BASE = [
    "Москва", "Санкт-Петербург", "Новосибирск", "Екатеринбург", "Казань", "Нижний Новгород",
    "Самара", "Омск", "Челябинск", "Ростов-на-Дону", "Уфа", "Красноярск", "Воронеж", "Пермь",
    "Волгоград", "Краснодар", "Саратов", "Тюмень", "Тольятти", "Ижевск", "Барнаул", "Ульяновск",
    "Иркутск", "Хабаровск", "Ярославль", "Владивосток", "Махачкала", "Томск", "Оренбург",
    "Кемерово", "Новокузнецк", "Рязань", "Астрахань", "Набережные Челны", "Пенза", "Липецк",
    "Киров", "Чебоксары", "Тула", "Калининград", "Балашиха", "Курск", "Ставрополь", "Улан-Удэ",
    "Тверь", "Магнитогорск", "Сочи", "Иваново", "Брянск", "Белгород", "Сургут", "Владимир",
    "Нижний Тагил", "Архангельск", "Чита", "Грозный", "Калуга", "Смоленск", "Волжский",
    "Курган", "Орёл", "Череповец", "Вологда", "Саранск", "Мурманск", "Якутск", "Тамбов",
    "Стерлитамак", "Грозный", "Кострома", "Петрозаводск", "Таганрог", "Нижневартовск",
    "Йошкар-Ола", "Братск", "Новороссийск", "Дзержинск", "Шахты", "Нальчик", "Орск",
    "Сыктывкар", "Нижнекамск", "Ангарск", "Старый Оскол", "Великий Новгород", "Благовещенск",
    "Псков", "Бийск", "Прокопьевск", "Химки", "Рыбинск", "Энгельс", "Армавир", "Подольск",
    "Королёв", "Южно-Сахалинск", "Балаково", "Северодвинск", "Абакан", "Мытищи",
]

CITY_PREFIX = ["Нов", "Верхне", "Нижне", "Старо", "Большие", "Малые", "Северный", "Южный"]
CITY_ROOT = ["гитск", "бург", "град", "поле", "линск", "дар", "ск", "поль", "дор", "минск"]

SKILL_BASE = [
    "Python", "SQL", "PostgreSQL", "Java", "Kotlin", "C++", "C#", "JavaScript", "TypeScript",
    "Go", "Rust", "1С", "Excel", "Word", "PowerPoint", "AutoCAD", "Photoshop", "Figma",
    "Git", "Docker", "Kubernetes", "Linux", "Bash", "Nginx", "Redis", "Kafka", "RabbitMQ",
    "MongoDB", "MySQL", "SQLite", "Elasticsearch", "Grafana", "Prometheus", "Terraform",
    "Ansible", "Jenkins", "GitLab CI", "React", "Vue", "Angular", "Node.js", "Django",
    "Flask", "FastAPI", "Spring", "Hibernate", "JUnit", "Selenium", "Pandas", "NumPy",
    "SciPy", "TensorFlow", "PyTorch", "scikit-learn", "MLflow", "Airflow", "Spark",
    "Hadoop", "Tableau", "Power BI", "SAP", "Oracle", "MS SQL Server", "HTML", "CSS",
    "Scrum", "Kanban", "Jira", "Confluence", "UML", "BPMN", "ERP", "CRM", "API",
    "REST", "GraphQL", "gRPC", "SOAP", "OAuth", "JWT", "SSL", "TCP/IP", "DNS",
    "Управление проектами", "Ведение переговоров", "Деловая переписка", "Английский язык",
    "Немецкий язык", "Работа в команде", "Тайм-менеджмент", "Лидерство", "Аналитика",
    "Статистика", "Бухгалтерский учет", "Налоговый учет", "Кадровое делопроизводство",
    "Техническая документация", "Продажи", "Маркетинг", "SEO", "SMM", "Копирайтинг",
    "Дизайн", "UX", "UI", "Тестирование", "DevOps", "Микросервисы", "Безопасность",
]

JOB_PREFIX = ["Ведущий", "Старший", "Младший", "Главный", "", "", ""]
JOB_TITLES = [
    "разработчик", "аналитик", "тестировщик", "инженер", "менеджер", "бухгалтер",
    "экономист", "юрист", "дизайнер", "архитектор", "администратор", "оператор",
    "специалист", "консультант", "маркетолог", "продавец", "кладовщик", "водитель",
    "электрик", "слесарь", "токарь", "сварщик", "машинист", "строитель", "прораб",
    "геодезист", "логист", "HR-менеджер", "рекрутер", "переводчик", "редактор",
    "журналист", "фотограф", "повар", "официант", "бариста", "медсестра", "врач",
    "фармацевт", "учитель", "воспитатель", "тренер", "агент", "риелтор",
]

FIRST_M = ["Александр", "Дмитрий", "Максим", "Сергей", "Андрей", "Алексей", "Иван", "Артём",
           "Илья", "Кирилл", "Никита", "Михаил", "Роман", "Егор", "Владимир", "Павел"]
FIRST_F = ["Анастасия", "Мария", "Анна", "Екатерина", "Дарья", "Алина", "Ирина", "Ольга",
           "Наталья", "Елена", "Татьяна", "Виктория", "Полина", "Софья", "Ксения", "Валерия"]
LAST = ["Иванов", "Смирнов", "Кузнецов", "Попов", "Васильев", "Петров", "Соколов", "Михайлов",
        "Новиков", "Фёдоров", "Морозов", "Волков", "Алексеев", "Лебедев", "Семёнов", "Егоров",
        "Павлов", "Козлов", "Степанов", "Николаев", "Орлов", "Андреев", "Макаров", "Никитин"]
LAST_F_SUFFIX = "а"
PATRONYMIC = ["Александрович", "Дмитриевич", "Сергеевич", "Андреевич", "Алексеевич", "Иванович",
              "Максимович", "Владимирович", "Павлович", "Романович"]
PATRONYMIC_F = ["Александровна", "Дмитриевна", "Сергеевна", "Андреевна", "Алексеевна", "Ивановна",
                "Максимовна", "Владимировна", "Павловна", "Романовна"]

COMPANY_FORM = ["ООО", "АО", "ПАО", "ИП"]
COMPANY_WORD = ["Вектор", "Темп", "Горизонт", "Альфа", "Омега", "Сигма", "Дельта", "Прайм",
                "Нева", "Волга", "Урал", "Сибирь", "Стимул", "Импульс", "Ритм", "Формат",
                "Прогресс", "Статус", "Тандем", "Контур", "Модуль", "Радар", "Спектр", "Атлант"]

EMPLOYMENT = ["full", "part", "remote", "shift", "internship"]
EMPLOYMENT_W = [0.55, 0.10, 0.20, 0.10, 0.05]

BASE_TS = datetime(2020, 1, 1, tzinfo=timezone.utc)


def city_name(i: int) -> str:
    if i < len(CITY_BASE):
        return CITY_BASE[i]
    return random.choice(CITY_PREFIX) + random.choice(CITY_ROOT) + f"-{i}"


def skill_name(i: int) -> str:
    if i < len(SKILL_BASE):
        return SKILL_BASE[i]
    return f"Навык-{i}"


def job_title() -> str:
    prefix = random.choice(JOB_PREFIX)
    base = random.choice(JOB_TITLES)
    return f"{prefix} {base}".strip().capitalize()


def full_name(gender: str) -> str:
    if gender == "male":
        return f"{random.choice(LAST)} {random.choice(FIRST_M)} {random.choice(PATRONYMIC)}"
    return f"{random.choice(LAST)}{LAST_F_SUFFIX} {random.choice(FIRST_F)} {random.choice(PATRONYMIC_F)}"


def company_name() -> str:
    return f"{random.choice(COMPANY_FORM)} «{random.choice(COMPANY_WORD)}-{random.randint(1, 999)}»"


def salary_pair() -> tuple[int, int]:
    lo = int(random.lognormvariate(11.5, 0.5) // 1000 * 1000)
    lo = max(20_000, min(lo, 900_000))
    hi = int(lo * random.uniform(1.1, 1.8) // 1000 * 1000)
    return lo, max(hi, lo)


def main() -> None:
    conn = psycopg.connect(**DB)
    conn.autocommit = True
    cur = conn.cursor()

    print("== cities", flush=True)
    with cur.copy("COPY cities (name, region, population) FROM STDIN") as copy:
        for i in range(N_CITIES):
            copy.write_row((city_name(i), random.choice(REGIONS), random.randint(5_000, 13_000_000)))

    print("== skills", flush=True)
    with cur.copy("COPY skills (name) FROM STDIN") as copy:
        for i in range(N_SKILLS):
            copy.write_row((skill_name(i),))

    print("== users", flush=True)
    roles = (
        ["employer"] * N_EMPLOYERS
        + ["candidate"] * N_CANDIDATES
        + ["analyst"] * N_ANALYSTS
        + ["admin"] * 5
    )
    random.shuffle(roles)
    with cur.copy("COPY users (email, password_hash, full_name, role, registered_at) FROM STDIN") as copy:
        for i, role in enumerate(roles):
            gender = random.choice(["male", "female"])
            ts = BASE_TS + timedelta(seconds=random.randint(0, 600 * 86400))
            copy.write_row((f"user{i + 1}@example.ru", "x" * 64, full_name(gender), role, ts))

    cur.execute("SELECT id FROM users WHERE role = 'employer' ORDER BY id")
    employer_user_ids = [r[0] for r in cur.fetchall()]
    cur.execute("SELECT id FROM users WHERE role = 'candidate' ORDER BY id")
    candidate_user_ids = [r[0] for r in cur.fetchall()]

    print("== employers", flush=True)
    with cur.copy("COPY employers (user_id, name, city_id, description) FROM STDIN") as copy:
        for uid in employer_user_ids:
            copy.write_row((uid, company_name(), random.randint(1, N_CITIES),
                            "Работодатель на российском рынке труда"))

    print("== candidates", flush=True)
    with cur.copy("COPY candidates (user_id, birth_date, gender) FROM STDIN") as copy:
        for uid in candidate_user_ids:
            gender = random.choice(["male", "female"])
            birth = datetime(1960, 1, 1) + timedelta(days=random.randint(0, 17_000))
            copy.write_row((uid, birth.date(), gender))

    print("== resumes", flush=True)
    resume_ids = []
    with cur.copy(
        "COPY resumes (candidate_id, city_id, title, desired_salary, experience_years, published_at) FROM STDIN"
    ) as copy:
        for i in range(N_RESUMES):
            cid = random.randint(1, N_CANDIDATES)
            lo, _ = salary_pair()
            ts = BASE_TS + timedelta(seconds=int((i / N_RESUMES) * 800 * 86400))
            copy.write_row((cid, random.randint(1, N_CITIES), job_title(), lo,
                            random.randint(0, 35), ts))
    cur.execute("SELECT id FROM resumes ORDER BY id")
    resume_ids = [r[0] for r in cur.fetchall()]

    print("== resume_skills", flush=True)
    with cur.copy("COPY resume_skills (resume_id, skill_id) FROM STDIN") as copy:
        for rid in resume_ids:
            for sid in random.sample(range(1, N_SKILLS + 1), RESUME_SKILLS_PER):
                copy.write_row((rid, sid))

    print("== vacancies", flush=True)
    with cur.copy(
        """COPY vacancies (employer_id, city_id, title, description, salary_from, salary_to,
                          employment_type, experience_required, published_at) FROM STDIN"""
    ) as copy:
        for i in range(N_VACANCIES):
            lo, hi = salary_pair()
            ts = BASE_TS + timedelta(seconds=int((i / N_VACANCIES) * 900 * 86400))
            copy.write_row((random.randint(1, N_EMPLOYERS), random.randint(1, N_CITIES),
                            job_title(), f"Описание вакансии {i + 1}. Требования и условия.",
                            lo, hi, random.choices(EMPLOYMENT, EMPLOYMENT_W)[0],
                            random.randint(0, 10), ts))
            if (i + 1) % 100_000 == 0:
                print(f"   vacancies: {i + 1}", flush=True)

    print("== vacancy_skills", flush=True)
    with cur.copy("COPY vacancy_skills (vacancy_id, skill_id) FROM STDIN") as copy:
        for vid in range(1, N_VACANCIES + 1):
            for sid in random.sample(range(1, N_SKILLS + 1), VACANCY_SKILLS_PER):
                copy.write_row((vid, sid))
            if vid % 100_000 == 0:
                print(f"   vacancy_skills: {vid}", flush=True)

    print("== responses", flush=True)
    seen = set()
    n = 0
    with cur.copy("COPY responses (vacancy_id, resume_id, status, responded_at) FROM STDIN") as copy:
        while n < N_RESPONSES:
            pair = (random.randint(1, N_VACANCIES), random.choice(resume_ids))
            if pair in seen:
                continue
            seen.add(pair)
            ts = BASE_TS + timedelta(seconds=random.randint(0, 900 * 86400))
            copy.write_row((pair[0], pair[1], random.choice(["sent", "viewed", "invited", "rejected"]), ts))
            n += 1
            if n % 100_000 == 0:
                print(f"   responses: {n}", flush=True)

    cur.execute("ANALYZE")
    for table in ("cities", "skills", "users", "employers", "candidates", "resumes",
                  "vacancies", "vacancy_skills", "resume_skills", "responses"):
        cur.execute(f"SELECT COUNT(*) FROM {table}")
        print(f"{table}: {cur.fetchone()[0]}")

    conn.close()
    print("DONE")


if __name__ == "__main__":
    main()
