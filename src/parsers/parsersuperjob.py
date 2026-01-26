import asyncio
import time

import structlog
from playwright.async_api import async_playwright

from src.core.database import close_db, init_db
from src.models.attributes import Attributes
from src.models.vacancies import Vacancy
from src.schemas.vacancies import VacancyCreate
from src.services import AttributeService, VacancyService

log = structlog.get_logger(__name__)


async def click_find_button(page):
    """
    Нажимает на кнопку "Найти" на странице SuperJob
    """
    selectors = [
        'button:has-text("Найти")',
        'button[type="submit"]',
        "button.f-test-button-Найти",
        'button[title="Найти"]',
        'button[aria-label*="Найти"]',
        'a:has-text("Найти")',
        "button._1BOkc",
        "button._3Fouc",
    ]

    for selector in selectors:
        try:
            log.info(f"Пробуем селектор: {selector}")
            button = await page.wait_for_selector(
                selector, state="visible", timeout=3000
            )

            if button:
                await button.scroll_into_view_if_needed()
                await button.click()
                await page.wait_for_timeout(2000)
                log.info(f"Кнопка 'Найти' нажата с селектором: {selector}")
                return True

        except Exception as e:
            log.debug(f"Селектор {selector} не сработал: {e}")
            continue

    log.error("Не удалось найти кнопку 'Найти' ни по одному селектору")
    timestamp = int(time.time())
    await page.screenshot(path=f"screenshots/find_button_error_{timestamp}.png")
    raise Exception("Кнопка 'Найти' не найдена")


async def parse_vacancy_data(page):
    """
    Парсит данные вакансии со страницы SuperJob
    """
    try:
        title_selectors = [
            "h1._3AsH8._7V-6O._1ZHgI._3PQAx._2m1Xd._3KGkE._1F2jB._3KRIK",
            "h1",
        ]
        title = "Не указано"
        for selector in title_selectors:
            title_element = await page.query_selector(selector)
            if title_element:
                title = await title_element.inner_text()
                if title and title.strip():
                    title = title.strip()
                    break

        salary_text = "Не указана"
        salary_container = await page.query_selector("span.aFXJ6.GfOgl")
        if salary_container:
            salary_parts = await salary_container.query_selector_all("span")
            salary_parts_text = []
            for part in salary_parts:
                text = await part.inner_text()
                if text:
                    salary_parts_text.append(text.strip())
            if salary_parts_text:
                salary_text = " ".join(salary_parts_text)

        company_name = "Не указано"
        company_selectors = [
            "a.f-test-link-Bilajn",
            "a._3AA34._3v83V._1-s6z",
            "a[href*='/clients/']",
        ]
        for selector in company_selectors:
            try:
                company_elem = await page.query_selector(selector)
                if company_elem:
                    company_name = await company_elem.inner_text()
                    if company_name and company_name.strip():
                        company_name = company_name.strip()
                        break
            except Exception:
                continue

        description_text = "Не указано"
        description_elem = await page.query_selector(
            "span.mrLsm._1WP-Q._3KGkE.NrB9b._2LsIK._3KRIK"
        )
        if description_elem:
            description_text = await description_elem.inner_text()
            if description_text:
                description_text = description_text.strip()

        experience = "Не указан"
        employment_type = "Не указан"
        schedule = "Не указан"
        hours = "Не указаны"
        work_format = "Не указан"

        badge_elements = await page.query_selector_all(
            "span._1eRBT._2hn5n.f-test-badge._2hRTP._15nZR._2lpFr"
        )
        for badge in badge_elements:
            badge_text = await badge.inner_text()
            if badge_text:
                badge_text = badge_text.strip()
                if "Опыт" in badge_text or "опыт" in badge_text:
                    experience = badge_text
                elif "занятость" in badge_text.lower():
                    employment_type = badge_text

        text_content = description_text.lower() if description_text else ""

        if employment_type == "Не указан":
            if "полная занятость" in text_content:
                employment_type = "Полная занятость"
            elif "частичная занятость" in text_content:
                employment_type = "Частичная занятость"
            elif "проектная работа" in text_content:
                employment_type = "Проектная работа"

        if "5/2" in description_text or "пять дней" in text_content:
            schedule = "5/2"
        elif "2/2" in description_text or "два через два" in text_content:
            schedule = "2/2"
        elif "сменный график" in text_content:
            schedule = "Сменный график"
        elif "плавающие выходные" in text_content:
            schedule = "Плавающие выходные"

        if "офис" in text_content and "удален" not in text_content:
            work_format = "Офис"
        elif "удален" in text_content or "remote" in text_content:
            work_format = "Удаленно"
        elif "гибрид" in text_content:
            work_format = "Гибрид"

        payment_frequency = None
        if "/месяц" in salary_text or "месяц" in salary_text:
            payment_frequency = "месяц"
        elif "/день" in salary_text or "день" in salary_text:
            payment_frequency = "день"
        elif "/час" in salary_text or "час" in salary_text:
            payment_frequency = "час"

        skills = []

        vacancy_data = {
            "company_name": company_name,
            "title": title,
            "salary": salary_text,
            "experience": experience,
            "schedule": schedule,
            "hours": hours,
            "work_format": work_format,
            "employment_type": employment_type,
            "payment_frequency": payment_frequency,
            "description": description_text,
            "skills": skills,
        }

        return vacancy_data

    except Exception as e:
        log.exception(f"Ошибка при парсинге данных вакансии: {e}")
        return {
            "company_name": "Ошибка парсинга",
            "title": "Ошибка парсинга",
            "salary": "Ошибка парсинга",
            "experience": "Ошибка парсинга",
            "schedule": "Ошибка парсинга",
            "hours": "Ошибка парсинга",
            "work_format": "Ошибка парсинга",
            "employment_type": "Ошибка парсинга",
            "payment_frequency": "Ошибка парсинга",
            "description": "Ошибка парсинга",
            "skills": [],
        }


async def save_vacancy_to_db(
    vacancy_data: dict,
    url: str,
    vacancy_service: VacancyService,
    attribute_service: AttributeService,
):
    """
    Сохраняет вакансию и её атрибуты в БД
    """
    try:
        vacancy_create = VacancyCreate(
            name=vacancy_data["title"],
            website_name="superjob.ru",
            salary=vacancy_data["salary"],
            website_url=url,
            original_text=vacancy_data["description"],
            job_id=None,
        )

        vacancy = await vacancy_service.create(vacancy_create)

        vacancy_model = await Vacancy.get(id=vacancy.id)

        attribute = await Attributes.create(
            vacancy_id=vacancy_model,
            company_name=vacancy_data["company_name"],
            description=vacancy_data["description"],
            payment_frequency=vacancy_data["payment_frequency"],
            experience=vacancy_data["experience"],
            employment_type=vacancy_data["employment_type"],
            hours=vacancy_data["hours"],
            schedule=vacancy_data["schedule"],
            work_format=vacancy_data["work_format"],
            skills=vacancy_data["skills"],
        )

        log.info(
            "Вакансия сохранена в БД",
            vacancy_id=vacancy.id,
            attribute_id=attribute.id,
            title=vacancy_data["title"],
        )

        return vacancy.id

    except Exception as e:
        log.exception(f"Ошибка при сохранении вакансии в БД: {e}")
        return None


async def process_vacancy_cards(
    page, page_number=1, global_index=0, vacancy_service=None, attribute_service=None
):
    """
    Обрабатывает все карточки вакансий на странице результатов поиска
    Возвращает количество обработанных вакансий
    """
    await page.wait_for_timeout(3000)

    try:
        await page.wait_for_selector('a[href*="/vakansii/"]', timeout=10000)
    except Exception:
        log.warning(f"Ссылки на вакансии не найдены на странице {page_number}")
        return global_index

    all_links = await page.query_selector_all('a[href*="/vakansii/"]')

    vacancy_links = []
    category_keywords = [
        "vechernyaya-rabota",
        "nochnaya-rabota",
        "rabota-v-vyhodnye",
        "podrabotka-na-vyhodnye",
        "razovaya-rabota",
        "segodnya",
        "promyshlennost",
        "polnyj-den",
        "smennyj-grafik",
        "vahta",
        "pryamoj-rabotodatel",
        "bez-opyta",
        "srednee",
        "rabota-dlya-pensionerov",
        "dlya-invalidov",
        "1x3-rabota",
        "2x2-rabota",
        "1x2-rabota",
        "1x1-rabota",
        "1x4-rabota",
        "rabota-nochyu",
        "nepolnyj-den",
        "rabota-s-prozhivaniem",
        "rabota-s-pitaniem",
        "rabota-oplata-ezhednevno",
        "na-domu",
        "podrabotka",
        "4-chasa-v-den",
    ]

    for link in all_links:
        href = await link.get_attribute("href")
        if href and "/vakansii/" in href and href.endswith(".html"):
            if href.startswith("/"):
                href = "https://vladivostok.superjob.ru" + href

            is_category = False
            for keyword in category_keywords:
                if keyword in href:
                    is_category = True
                    break

            if is_category:
                continue

            if "-" in href:
                parts = href.split("-")
                last_part = parts[-1].replace(".html", "")
                if last_part.isdigit():
                    if href not in vacancy_links:
                        vacancy_links.append(href)

    if not vacancy_links:
        log.warning(f"Не найдено ссылок на вакансии на странице {page_number}")
        return global_index

    log.info(
        f"📄 Страница {page_number}: найдено {len(vacancy_links)} вакансий для обработки"
    )

    for local_index, vacancy_url in enumerate(vacancy_links, 1):
        global_index += 1
        try:
            log.info(
                f"Обработка вакансии {global_index} "
                f"(страница {page_number}, вакансия "
                f"{local_index}/{len(vacancy_links)}): {vacancy_url}"
            )

            new_page = await page.context.new_page()

            try:
                await new_page.goto(
                    vacancy_url, wait_until="domcontentloaded", timeout=30000
                )
                await new_page.wait_for_timeout(3000)

                h1_element = await new_page.wait_for_selector("h1", timeout=10000)
                if not h1_element:
                    log.warning(
                        f"Не найден заголовок на странице {vacancy_url}, пропускаем"
                    )
                    continue

                title_text = await h1_element.inner_text()
                if not title_text or title_text.strip() == "":
                    log.warning(
                        f"Пустой заголовок на странице {vacancy_url}, пропускаем"
                    )
                    continue

                title_lower = title_text.lower().strip()

                category_patterns = [
                    "вакансии" in title_lower and "во владивостоке" in title_lower,
                    "работа во владивостоке" in title_lower
                    and len(title_lower.split()) > 4,
                    "свежие вакансии" in title_lower,
                    title_lower.startswith("вакансии от")
                    or title_lower.startswith("вакансии "),
                    "работа для" in title_lower and "во владивостоке" in title_lower,
                    "работа по графику" in title_lower
                    and "во владивостоке" in title_lower,
                    "работа с" in title_lower and "во владивостоке" in title_lower,
                    "работа на" in title_lower
                    and "во владивостоке" in title_lower
                    and len(title_lower.split()) > 5,
                ]

                if any(category_patterns):
                    log.info(f"Пропускаем категорию: {title_text[:60]}...")
                    continue

                vacancy_data = await parse_vacancy_data(new_page)

                if (
                    vacancy_data["title"] == "Ошибка парсинга"
                    or vacancy_data["company_name"] == "Ошибка парсинга"
                ):
                    log.warning(
                        f"Ошибка парсинга данных для {vacancy_url}, пропускаем"
                    )
                    continue

                if vacancy_service and attribute_service:
                    vacancy_id = await save_vacancy_to_db(
                        vacancy_data, vacancy_url, vacancy_service, attribute_service
                    )
                    if vacancy_id:
                        log.info(
                            f"Вакансия {global_index} "
                            f"сохранена в БД (ID: {vacancy_id})"
                        )
                    else:
                        log.warning(
                            f"Не удалось сохранить вакансию {global_index} в БД"
                        )

            except Exception as e:
                log.exception(f"Ошибка при обработке вакансии {vacancy_url}: {e}")
                timestamp = int(time.time())
                await new_page.screenshot(
                    path=f"screenshots/vacancy_error_{global_index}_{timestamp}.png"
                )
            finally:
                await new_page.close()
                log.info(f"Закрыта вкладка вакансии {global_index}")

        except Exception as e:
            log.exception(f"Ошибка при открытии вакансии {global_index}: {e}")
            continue

    log.info(
        f"Страница {page_number} обработана. "
        f"Обработано вакансий на странице: {len(vacancy_links)}"
    )
    return global_index


async def go_to_next_page(page):
    """
    Переходит на следующую страницу результатов поиска
    Возвращает True если переход успешен, False если это последняя страница
    """
    try:
        await page.wait_for_timeout(2000)

        next_button = await page.query_selector("a.f-test-link-Dalshe")

        if not next_button:
            log.info("Кнопка 'Дальше' не найдена, это последняя страница")
            return False

        is_disabled = await next_button.get_attribute("disabled")
        if is_disabled:
            log.info("Кнопка 'Дальше' отключена, это последняя страница")
            return False

        await next_button.scroll_into_view_if_needed()
        await next_button.click()

        await page.wait_for_timeout(5000)

        try:
            await page.wait_for_selector('a[href*="/vakansii/"]', timeout=10000)
        except Exception:
            log.warning("Ссылки на вакансии не появились после перехода")
            return False

        log.info("Переход на следующую страницу выполнен")
        return True

    except Exception as e:
        log.exception(f"Ошибка при переходе на следующую страницу: {e}")
        return False


async def main():
    log.info("Начало работы парсера SuperJob")

    await init_db()
    log.info("БД инициализирована")

    vacancy_service = VacancyService()
    attribute_service = AttributeService()

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir="./browse_fingerprints/hh_fingerprint",
            headless=False,
            viewport={"width": 1920, "height": 1080},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36"
            ),
            args=[
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-blink-features=AutomationControlled",
                "--disable-features=IsolateOrigins,site-per-process",
                "--disable-extensions",
                "--no-default-browser-check",
                "--no-first-run",
                "--disable-default-apps",
            ],
        )

        page = context.pages[0] if context.pages else await context.new_page()

        try:
            url = "https://vladivostok.superjob.ru/"
            log.info(f"Переход на {url}")
            await page.goto(url)
            log.info("Страница загружена")

            await page.wait_for_timeout(3000)

            await click_find_button(page)

            await page.wait_for_timeout(5000)

            page_number = 1
            global_index = 0

            while True:
                log.info(f"Начинаем обработку страницы {page_number}")

                global_index = await process_vacancy_cards(
                    page, page_number, global_index, vacancy_service, attribute_service
                )

                has_next_page = await go_to_next_page(page)

                if not has_next_page:
                    log.info("Это была последняя страница")
                    break

                page_number += 1

            log.info(
                f"Обработка всех страниц завершена. "
                f"Всего обработано вакансий: {global_index}"
            )

        except Exception as e:
            log.exception(f"Произошла ошибка: {e}")
            timestamp = int(time.time())
            await page.screenshot(path=f"screenshots/error_{timestamp}.png")
            log.info(f"Скриншот ошибки сохранён: error_{timestamp}.png")
        finally:
            timestamp = int(time.time())
            screenshot_path = f"screenshots/{timestamp}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            log.info(f"Скриншот сохранён: {screenshot_path}")
            await context.close()
            log.info("Браузер закрыт")

            await close_db()
            log.info("Соединение с БД закрыто")


if __name__ == "__main__":
    asyncio.run(main())
