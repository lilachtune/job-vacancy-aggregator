import asyncio
import re
from typing import Dict, List, Set, Tuple

from rapidfuzz import fuzz

from src.core.database import close_db, init_db
from src.models.jobs import Job
from src.models.vacancies import Vacancy

# Карта групп профессий -> ключевые слова в названии
PROFESSION_GROUPS: Dict[str, List[str]] = {
    "developer": [
        "разработчик",
        "программист",
        "developer",
        "software engineer",
        "инженер-программист",
        "backend",
        "front-end",
        "frontend",
        "fullstack",
        "python",
        "java",
        "golang",
        "php",
        "js",
        "javascript",
        "typescript",
        "ai",
    ],
    "admin": [
        "администратор",
        "сисадмин",
        "системный администратор",
        "devops",
        "site reliability engineer",
        "sre",
    ],
    "manager": [
        "менеджер",
        "менеджер по продажам",
        "manager",
        "manager sales",
        "account manager",
        "торговый представитель",
    ],
    "sales": [
        "продавец",
        "продавец-консультант",
        "sales",
        "sales manager",
        "sales representative",
        "консультант",
    ],
    "analyst": [
        "аналитик",
        "data analyst",
        "business analyst",
        "системный аналитик",
        "продуктовый аналитик",
    ],
    "support": [
        "оператор",
        "специалист поддержки",
        "support",
        "call-центр",
        "колл-центр",
        "служба поддержки",
    ],
    "designer": [
        "дизайнер",
        "designer",
        "ui/ux designer",
        "ui designer",
        "ux designer",
    ],
    "marketing": [
        "маркетинг",
        "marketing",
        "marketing manager",
        "marketing specialist",
    ],
    "hr": [
        "hr",
        "hr manager",
        "hr specialist",
        "hr recruiter",
        "hr consultant",
        "специалист по подбору персонала",
        "recruiter",
        "recruiting",
        "recruiting manager",
        "recruiting specialist",
        "recruiting recruiter",
        "recruiting consultant",
        "recruiting hr",
        "recruiting hr manager",
        "recruiting hr specialist",
        "recruiting hr recruiter",
        "recruiting hr consultant",
    ],
    "QA": [
        "QA",
        "qa",
        "QA manager",
        "QA specialist",
        "QA recruiter",
        "QA consultant",
        "QA hr",
        "QA hr manager",
        "QA hr specialist",
        "тестировщик",
    ],
    "driver": [
        "водитель",
        "driver",
        "машинист",
    ],
    "cook": [
        "повар",
        "cook",
        "повар-кондитер",
        "повар-кондитер",
        "шеф-повар",
        "шеф",
    ],
    "delivery": [
        "курьер",
        "delivery",
        "курьер-доставщик",
        "курьер-доставщик",
    ],
    "other": [],
}


def normalize_title(title: str) -> str:
    """
    Агрессивная нормализация названия:
    - lower
    - убираем лишние пробелы
    - убираем пунктуацию (кроме дефиса)
    """
    if not title:
        return ""

    text = title.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s\-]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def detect_profession_group(title: str) -> str:
    """
    Определяем «эссенцию» профессии по ключевым словам.
    Возвращаем ключ из PROFESSION_GROUPS.
    """
    norm = normalize_title(title)

    for group, keywords in PROFESSION_GROUPS.items():
        for kw in keywords:
            if kw in norm:
                return group

    return "other"


def fuzzy_title_similarity(t1: str, t2: str) -> int:
    """
    Неточное сравнение двух нормализованных названий.
    Берём максимум из нескольких метрик rapidfuzz.
    """
    return max(
        fuzz.ratio(t1, t2),
        fuzz.partial_ratio(t1, t2),
        fuzz.token_sort_ratio(t1, t2),
        fuzz.token_set_ratio(t1, t2),
    )


async def fetch_vacancies_without_job() -> List[Vacancy]:
    """
    Берём только вакансии, у которых ещё не проставлен job_id.
    Если хотите переразметить все — уберите .filter(job_id=None).
    """
    return await Vacancy.filter(job_id=None).all()


async def deduplicate_vacancies_by_title(
    threshold: int = 85,
    min_cluster_size: int = 1,
) -> None:
    """
    Дедупликация вакансий по названию.
    Для каждого кластера создаётся Job и всем вакансиям в кластере проставляется job_id.

    threshold: порог похожести названий (0–100)
    min_cluster_size: минимальный размер кластера для создания Job
                      (1 — создавать Job даже для одиночных вакансий,
                       2 — только для реальных дубликатов)
    """
    vacancies = await fetch_vacancies_without_job()
    if not vacancies:
        print("Нет вакансий без job_id — нечего дедуплицировать.")
        return

    # 1. Разложим по группам профессий
    by_group: Dict[str, List[Tuple[Vacancy, str]]] = {}
    for v in vacancies:
        group = detect_profession_group(v.name or "")
        norm_title = normalize_title(v.name or "")
        by_group.setdefault(group, []).append((v, norm_title))

    total_jobs_created = 0
    total_vacancies_linked = 0

    # 2. Внутри каждой группы — кластеризация по fuzzy-похожести названий
    for group, items in by_group.items():
        if not items:
            continue

        used: Set[int] = set()

        print(f"\n=== Группа профессий: {group} ===")
        print(f"Всего вакансий в группе: {len(items)}")

        for i, (base_vac, base_norm) in enumerate(items):
            if base_vac.id in used:
                continue

            cluster: List[Vacancy] = [base_vac]
            used.add(base_vac.id)

            for j in range(i + 1, len(items)):
                other_vac, other_norm = items[j]
                if other_vac.id in used:
                    continue

                score = fuzzy_title_similarity(base_norm, other_norm)
                if score >= threshold:
                    cluster.append(other_vac)
                    used.add(other_vac.id)

            if len(cluster) < min_cluster_size:
                continue

            # Выбираем "каноническое" название для Job:
            # самое длинное название в кластере
            canonical_vacancy = max(
                cluster,
                key=lambda v: len((v.name or "").strip()),
            )
            canonical_title = canonical_vacancy.name.strip()

            job = await Job.create(name=canonical_title)
            total_jobs_created += 1

            # Проставляем job_id для всех вакансий в кластере
            for vacancy in cluster:
                vacancy.job_id = job
                await vacancy.save()
                total_vacancies_linked += 1

            print(
                f"\nСоздан Job[{job.id}] '{job.name}' для кластера из "
                f"{len(cluster)} вакансий:"
            )
            for v in cluster:
                print(f"  Vacancy[{v.id}] '{v.name}' ({v.website_name})")

    print(
        f"\nГотово. Создано Job: {total_jobs_created}, "
        f"вакансий привязано к Job: {total_vacancies_linked}."
    )


async def main() -> None:
    await init_db()
    try:
        await deduplicate_vacancies_by_title(
            threshold=70,
            min_cluster_size=1,
        )
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(main())
