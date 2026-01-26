from __future__ import annotations

import re
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel
from tortoise.expressions import Q

from src.core.config import settings
from src.core.database import close_db, init_db
from src.core.logger_setup import setup_logging
from src.models.attributes import Attributes
from src.models.jobs import Job
from src.models.vacancies import Vacancy

setup_logging(environment=settings.environment, debug=settings.debug)

BASE_DIR = Path(__file__).resolve().parent
UI_DIR = BASE_DIR / "design"


class SearchResultItem(BaseModel):
    job_id: int
    title: str
    min_salary: Optional[int]
    offers_count: int
    sites: List[str]


class SearchResponse(BaseModel):
    total: int
    items: List[SearchResultItem]


class ProductOffer(BaseModel):
    id: int
    website_name: str
    website_url: str
    salary: Optional[str]
    parsed_salary_from: Optional[int]
    parsed_salary_to: Optional[int]
    company_name: Optional[str]
    experience: Optional[str]
    schedule: Optional[str]
    work_format: Optional[str]
    employment_type: Optional[str]


class ProductDetail(BaseModel):
    job_id: int
    title: str
    offers_count: int
    min_salary: Optional[int]
    max_salary: Optional[int]
    sites: List[str]
    offers: List[ProductOffer]


app = FastAPI(title="Vacancy Search", version=settings.app_version)


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


@app.on_event("shutdown")
async def on_shutdown() -> None:
    await close_db()


def _parse_salary_to_numbers(value: Optional[str]) -> List[int]:
    """
    Парсер зарплаты из строк HH/SJ/Zarplata.
    Извлекает все числа и возвращает их как список int.
    """
    if not value:
        return []

    numbers: List[int] = []
    for match in re.findall(r"\d[\d\s]*", value):
        cleaned = match.replace(" ", "")
        try:
            numbers.append(int(cleaned))
        except ValueError:
            continue
    return numbers


@app.get("/", response_class=FileResponse)
async def index() -> FileResponse:
    """
    HTML-страница с поиском.
    """
    index_path = UI_DIR / "index.html"
    if not index_path.is_file():
        raise HTTPException(status_code=500, detail="Фронтенд не найден")
    return FileResponse(index_path)


@app.get("/product/{job_id}", response_model=ProductDetail)
async def get_product(job_id: int) -> ProductDetail:
    """
    Детальная информация о профессии (Job) и всех связанных вакансиях (offers).
    """
    job = await Job.filter(id=job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Профессия не найдена")

    vacancies = await Vacancy.filter(job_id=job).order_by("id")

    offers: List[ProductOffer] = []
    all_salary_numbers: List[int] = []
    sites_set: set[str] = set()

    for vac in vacancies:
        sites_set.add(vac.website_name)

        salary_numbers = _parse_salary_to_numbers(vac.salary)
        all_salary_numbers.extend(salary_numbers)

        
        attr = await Attributes.filter(vacancy_id=vac).first()

        offers.append(
            ProductOffer(
                id=vac.id,
                website_name=vac.website_name,
                website_url=vac.website_url,
                salary=vac.salary,
                parsed_salary_from=min(salary_numbers) if salary_numbers else None,
                parsed_salary_to=max(salary_numbers) if salary_numbers else None,
                company_name=getattr(attr, "company_name", None) if attr else None,
                experience=getattr(attr, "experience", None) if attr else None,
                schedule=getattr(attr, "schedule", None) if attr else None,
                work_format=getattr(attr, "work_format", None) if attr else None,
                employment_type=(
                    getattr(attr, "employment_type", None) if attr else None
                ),
            )
        )

    min_salary = min(all_salary_numbers) if all_salary_numbers else None
    max_salary = max(all_salary_numbers) if all_salary_numbers else None

    return ProductDetail(
        job_id=job.id,
        title=job.name,
        offers_count=len(offers),
        min_salary=min_salary,
        max_salary=max_salary,
        sites=sorted(sites_set),
        offers=offers,
    )


@app.get("/search", response_model=SearchResponse)
async def search(
    q: str = Query(..., min_length=1, description="Поисковый запрос")
) -> SearchResponse:
    """
    Поиск профессий по названию (Job.name) и связанным вакансиям.
    """
    query = q.strip()
    if not query:
        return SearchResponse(total=0, items=[])

    # 1. Найти подходящие Job по названию
    jobs_by_name = await Job.filter(name__icontains=query).prefetch_related("vacancies")
    job_ids: set[int] = {job.id for job in jobs_by_name}

    # 2. Найти Job через связанные Vacancy (по названию вакансии или описанию)
    more_vacancies = await Vacancy.filter(
        Q(name__icontains=query) | Q(original_text__icontains=query)
    ).all()

    for vac in more_vacancies:
        if getattr(vac, "job_id_id", None) is not None:
            job_ids.add(vac.job_id_id)

    if not job_ids:
        return SearchResponse(total=0, items=[])

    jobs = (
        await Job.filter(id__in=list(job_ids))
        .prefetch_related("vacancies")
        .order_by("name")
    )

    items: List[SearchResultItem] = []
    for job in jobs:
        salaries: List[int] = []
        sites: set[str] = set()

        for vac in job.vacancies:
            sites.add(vac.website_name)
            salaries.extend(_parse_salary_to_numbers(vac.salary))

        min_salary = min(salaries) if salaries else None

        items.append(
            SearchResultItem(
                job_id=job.id,
                title=job.name,
                min_salary=min_salary,
                offers_count=len(job.vacancies),
                sites=sorted(sites),
            )
        )

    return SearchResponse(total=len(items), items=items)


@app.get("/product-page/{job_id}", response_class=FileResponse)
async def product_page(job_id: int) -> FileResponse:
    """
    HTML-страница с деталями профессии.
    """
    product_path = UI_DIR / "product.html"
    if not product_path.is_file():
        raise HTTPException(status_code=500, detail="Фронтенд не найден")
    return FileResponse(product_path)
