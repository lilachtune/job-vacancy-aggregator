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

_MAX_VACANCIES = 1500


async def click_search_button(page):
    try:
        search_button = await page.wait_for_selector(
            'button[data-qa="search-button"]',
            state="visible",
            timeout=10000,
        )

        if search_button:
            await search_button.scroll_into_view_if_needed()

            await search_button.click()

            await page.wait_for_timeout(1000)

            log.info("Кнопка 'Найти' успешно нажата")
            return True
        else:
            log.info("Кнопка 'Найти' не найдена")
            return False

    except Exception as e:
        log.exception(f"Ошибка при нажатии кнопки: {e}")
        return False


async def close_registration_popup(page):
    try:
        await page.wait_for_timeout(1000)

        close_button = await page.query_selector(
            'button[aria-label="Закрыть"], button[data-qa="close"], '
            '.bloko-modal-close-button, [class*="close"]'
        )
        if close_button:
            await close_button.click()
            log.info("Всплывающее окно закрыто через кнопку закрытия")
            await page.wait_for_timeout(1000)
            return True

        await page.keyboard.press("Escape")
        await page.wait_for_timeout(1000)

        await page.click("body", position={"x": 100, "y": 100})
        await page.wait_for_timeout(1000)

        log.info("Всплывающее окно закрыто")
        return True

    except Exception as e:
        log.exception(f"Ошибка при закрытии всплывающего окна: {e}")
        return False


async def save_vacancy_to_db(
    vacancy_data: dict,
    url: str,
    vacancy_service: VacancyService,
    attribute_service: AttributeService,
):
    try:
        vacancy_create = VacancyCreate(
            name=vacancy_data["title"],
            website_name="zarplata.ru",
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


async def open_vacancy_and_screenshot(
    page, href, global_index, page_number, vacancy_service, attribute_service
):
    try:
        if not href:
            log.warning(f"Карточка {global_index + 1}: не найден href")
            return False

        new_page = await page.context.new_page()

        await new_page.goto(href, wait_until="load")
        await new_page.wait_for_timeout(2000)

        vacancy_data = await parse_vacancy_data(new_page)
        vacancy_id = await save_vacancy_to_db(
            vacancy_data, href, vacancy_service, attribute_service
        )

        await new_page.close()

        return vacancy_id is not None

    except Exception as e:
        log.exception(f"Ошибка при открытии вакансии {global_index + 1}: {e}")
        return False


async def process_page_vacancies(
    page, global_index_start, page_number, vacancy_service, attribute_service
):
    try:
        await page.wait_for_selector(
            'a[data-qa="serp-item__title"]', state="visible", timeout=10000
        )

        vacancy_cards = await page.query_selector_all('a[data-qa="serp-item__title"]')

        if len(vacancy_cards) == 0:
            log.warning(f"Карточки вакансий не найдены на странице {page_number}")
            return 0

        log.info(
            f"Найдено {len(vacancy_cards)} карточек вакансий на странице {page_number}"
        )

        hrefs = []
        for card in vacancy_cards:
            try:
                href = await card.get_attribute("href")
                if href:
                    if not href.startswith("http"):
                        href = f"https://vladivostok.zarplata.ru{href}"
                    hrefs.append(href)
            except Exception as e:
                log.warning(f"Не удалось получить href карточки: {e}")
                continue

        log.info(f"Собрано {len(hrefs)} ссылок на вакансии со страницы {page_number}")

        processed = 0
        for i, href in enumerate(hrefs):
            global_index = global_index_start + i
            log.info(
                f"Обработка карточки {global_index + 1} "
                f"(страница {page_number}, позиция {i + 1})"
            )
            if await open_vacancy_and_screenshot(
                page,
                href,
                global_index,
                page_number,
                vacancy_service,
                attribute_service,
            ):
                processed += 1
            await page.wait_for_timeout(1000)

        log.info(f"Обработано {processed} карточек вакансий на странице {page_number}")
        return processed

    except Exception as e:
        log.exception(f"Ошибка при обработке карточек на странице {page_number}: {e}")
        return 0


async def go_to_next_page(page):
    try:
        next_button = await page.query_selector('a[data-qa="pager-next"]')

        if not next_button:
            log.info("Кнопка 'Следующая страница' не найдена")
            return False

        is_disabled = await next_button.get_attribute("aria-disabled")
        if is_disabled == "true":
            log.info("Кнопка 'Следующая страница' отключена, это последняя страница")
            return False

        await next_button.click()
        await page.wait_for_load_state("load")
        await page.wait_for_timeout(2000)

        log.info("Переход на следующую страницу выполнен")
        return True

    except Exception as e:
        log.exception(f"Ошибка при переходе на следующую страницу: {e}")
        return False


async def click_on_specific_vacancy_card_new_tab(
    page, card, vacancy_service, attribute_service
):
    try:
        href = await card.get_attribute("href")

        if not href:
            return None

        new_page = await page.context.new_page()

        await new_page.goto(href)

        await new_page.wait_for_selector(
            "h1, .vacancy-title", state="visible", timeout=5000
        )

        vacancy_data = await parse_vacancy_data(new_page)

        log.info("Парсинг данных вакансии:", **vacancy_data)

        vacancy_id = await save_vacancy_to_db(
            vacancy_data, href, vacancy_service, attribute_service
        )

        await new_page.wait_for_timeout(3000)

        await new_page.close()

        return href if vacancy_id else None

    except Exception as e:
        log.exception(f"Ошибка при открытии вакансии в новой вкладке: {e}")
        return None


async def parse_vacancy_data(page):
    try:
        title_element = await page.query_selector('h1[data-qa="vacancy-title"]')
        title = await title_element.inner_text() if title_element else "Не указано"

        salary_element = await page.query_selector(
            'span[data-qa="vacancy-salary-compensation-type-net"]'
        )
        salary = await salary_element.inner_text() if salary_element else "Не указана"

        experience_element = await page.query_selector(
            'p[data-qa="work-experience-text"] span[data-qa="vacancy-experience"]'
        )
        experience = (
            await experience_element.inner_text() if experience_element else "Не указан"
        )

        schedule_element = await page.query_selector(
            'p[data-qa="work-schedule-by-days-text"]'
        )
        schedule = (
            await schedule_element.inner_text() if schedule_element else "Не указан"
        )

        hours_element = await page.query_selector(
            'div[data-qa="working-hours-text"] span.text--xmNTy6IsSzcA0FG8'
        )
        hours = await hours_element.inner_text() if hours_element else "Не указаны"

        work_format = "Не указан"
        format_element = await page.query_selector('p[data-qa="work-formats-text"]')
        if format_element:
            format_text = await format_element.inner_text()
            if format_text and format_text.strip():
                work_format = format_text.strip().replace("Формат работы:", "").strip()

        employment_type = "Не указан"
        employment_container = await page.query_selector(
            'div[data-qa="common-employment-text"]'
        )
        if employment_container:
            employment_texts = []
            employment_spans = await employment_container.query_selector_all(
                "span.text--xmNTy6IsSzcA0FG8"
            )
            for span in employment_spans:
                text = await span.inner_text()
                if text and text.strip():
                    employment_texts.append(text.strip())
            if employment_texts:
                employment_type = ", ".join(employment_texts)

        payment_element = await page.query_selector(
            'p[data-qa="compensation-frequency-text"]'
        )
        payment_frequency = (
            await payment_element.inner_text() if payment_element else "Не указана"
        )

        description_element = await page.query_selector(
            'div[data-qa="vacancy-description"]'
        )
        description = (
            await description_element.inner_text()
            if description_element
            else "Не указано"
        )

        company_name = "Не указано"
        company_container = await page.query_selector('div[data-qa="vacancy-company"]')
        if company_container:
            company_details = await company_container.query_selector(
                'div[data-qa="vacancy-company__details"]'
            )
            if company_details:
                company_span = await company_details.query_selector(
                    "span.magritte-text___pbpft_4-3-5"
                )
                if company_span:
                    company_name = await company_span.inner_text()

        skills = []
        skills_elements = await page.query_selector_all('li[data-qa="skills-element"]')

        for skill_element in skills_elements:
            try:
                label_element = await skill_element.query_selector(
                    ".magritte-tag__label___YHV-o_5-0-2"
                )
                if not label_element:
                    label_element = await skill_element.query_selector(
                        ".magritte-tag__label___YHV-o_4-0-20"
                    )
                if label_element:
                    skill_text = await label_element.inner_text()
                    if skill_text and skill_text.strip():
                        skills.append(skill_text.strip())
            except Exception as e:
                log.exception(f"Ошибка при парсинге навыков: {e}")

        if len(skills) == 0:
            ul_element = await page.query_selector(
                "ul.vacancy-skill-list--JsTYRZ5o6dsoavK7"
            )
            if ul_element:
                li_elements = await ul_element.query_selector_all("li")
                for li_element in li_elements:
                    try:
                        label_element = await li_element.query_selector(
                            ".magritte-tag__label___YHV-o_5-0-2"
                        )
                        if not label_element:
                            label_element = await li_element.query_selector(
                                ".magritte-tag__label___YHV-o_4-0-20"
                            )
                        if label_element:
                            skill_text = await label_element.inner_text()
                            if skill_text and skill_text.strip():
                                skills.append(skill_text.strip())
                    except Exception as e:
                        log.exception(f"Ошибка при парсинге навыков: {e}")

        vacancy_data = {
            "company_name": company_name.strip(),
            "title": title.strip(),
            "salary": salary.strip(),
            "experience": experience.strip(),
            "schedule": schedule.strip(),
            "hours": hours.strip(),
            "work_format": work_format.strip(),
            "employment_type": employment_type.strip(),
            "payment_frequency": payment_frequency.strip(),
            "description": description.strip(),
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
            "skills": "Ошибка парсинга",
        }


async def process_all_cards_on_all_pages(page, vacancy_service, attribute_service):
    all_vacancy_urls = []
    page_number = 1

    log.info(f"Начинаем обработку страницы {page_number}")

    while True:
        try:
            await page.wait_for_selector(
                'a[data-qa="serp-item__title"]', state="visible", timeout=10000
            )

            vacancy_cards = await page.query_selector_all(
                'a[data-qa="serp-item__title"]'
            )

            if len(vacancy_cards) == 0:
                log.info("Карточки вакансий не найдены на странице")
                break

            log.info(
                f"Найдено {len(vacancy_cards)} "
                f"карточек вакансий на странице {page_number}"
            )

            for i in range(len(vacancy_cards)):
                try:
                    vacancy_url = await click_on_specific_vacancy_card_new_tab(
                        page, vacancy_cards[i], vacancy_service, attribute_service
                    )

                    if vacancy_url:
                        all_vacancy_urls.append(vacancy_url)
                        log.info(
                            f"Обработана карточка {i + 1} из "
                            f"{len(vacancy_cards)} на странице {page_number}"
                        )
                    else:
                        log.info(
                            f"Не удалось обработать карточку "
                            f"{i + 1} на странице {page_number}"
                        )

                except Exception as e:
                    log.exception(
                        f"Ошибка при обработке карточки "
                        f"{i + 1} на странице {page_number}: {e}"
                    )
                    continue

            log.info(
                f"Обработано вакансий на странице {page_number}: {len(vacancy_cards)}"
            )

            try:
                page_numbers = await page.query_selector_all('a[data-qa="pager-page"]')

                if not page_numbers:
                    log.info("Элементы пагинации не найдены, это последняя страница")
                    break

                current_page_element = await page.query_selector(
                    'a[data-qa="pager-page"][aria-current="true"]'
                )
                if not current_page_element:
                    log.info("Не удалось определить текущую страницу")
                    break

                current_page_text = await current_page_element.inner_text()
                current_page_number = int(current_page_text.strip())

                next_page_number = current_page_number + 1

                next_page_element = None
                for page_elem in page_numbers:
                    page_text = await page_elem.inner_text()
                    if page_text.strip() == str(next_page_number):
                        next_page_element = page_elem
                        break

                if not next_page_element:
                    log.info(
                        f"Следующая страница {next_page_number} "
                        "не найдена, это последняя страница"
                    )
                    break

                await next_page_element.click()

                await page.wait_for_load_state("networkidle")

                await page.wait_for_selector(
                    'a[data-qa="serp-item__title"]', state="visible", timeout=5000
                )

                page_number = next_page_number
                log.info(f"Перешли на страницу {page_number}")

                await page.wait_for_timeout(2000)

            except Exception as e:
                log.exception(f"Ошибка при переходе на следующую страницу: {e}")
                try:
                    page_numbers = await page.query_selector_all(
                        'a[data-qa="pager-page"]'
                    )
                    if page_numbers:
                        last_page_element = page_numbers[-1]
                        last_page_text = await last_page_element.inner_text()
                        last_page_number = int(last_page_text.strip())

                        if page_number >= last_page_number:
                            log.info(
                                f"Достигнута последняя страница {last_page_number}"
                            )
                            break
                        else:
                            log.info("Попробуем перейти на следующую страницу вручную")
                            current_url = page.url
                            if "page=" in current_url:
                                new_url = current_url.replace(
                                    f"page={page_number-1}", f"page={page_number}"
                                )
                                await page.goto(new_url, wait_until="networkidle")
                                await page.wait_for_selector(
                                    'a[data-qa="serp-item__title"]',
                                    state="visible",
                                    timeout=5000,
                                )
                                page_number += 1
                                log.info(f"Успешно перешли на страницу {page_number}")
                            else:
                                log.info(
                                    "Не удалось определить URL для следующей страницы"
                                )
                                break
                    else:
                        log.info("Не найдены элементы пагинации")
                        break
                except Exception as inner_e:
                    log.exception(
                        "Ошибка при альтернативном переходе "
                        f"на следующую страницу: {inner_e}"
                    )
                    break

            if len(all_vacancy_urls) >= _MAX_VACANCIES:
                log.info(
                    f"Достигнуто максимальное количество вакансий: {_MAX_VACANCIES}"
                )
                break

        except Exception as e:
            log.exception(f"Ошибка при обработке страницы {page_number}: {e}")
            break

    log.info(
        "Обработка всех страниц завершена. "
        f"Всего обработано вакансий: {len(all_vacancy_urls)}"
    )
    return all_vacancy_urls


async def main():
    log.info("Начало работы парсера HH")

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
            url = "https://vladivostok.zarplata.ru/"
            await page.goto(url, wait_until="load")
            await page.wait_for_timeout(3000)

            timestamp = int(time.time())
            screenshot_path = f"screenshots/initial_{timestamp}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            log.info(f"📸 Скриншот после захода на сайт сохранён: {screenshot_path}")

            await close_registration_popup(page)
            await page.wait_for_timeout(2000)

            await click_search_button(page)
            await page.wait_for_timeout(3000)

            await close_registration_popup(page)
            await page.wait_for_timeout(2000)

            timestamp = int(time.time())
            screenshot_path = f"screenshots/after_search_{timestamp}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            log.info(
                f"📸 Скриншот после нажатия кнопки 'Найти' сохранён: {screenshot_path}"
            )

            page_number = 1
            global_vacancy_index = 0
            total_processed = 0

            while True:
                log.info(f"Обработка страницы {page_number}")

                processed = await process_page_vacancies(
                    page,
                    global_vacancy_index,
                    page_number,
                    vacancy_service,
                    attribute_service,
                )
                total_processed += processed
                global_vacancy_index += processed

                if not await go_to_next_page(page):
                    log.info("Достигнута последняя страница")
                    break

                page_number += 1

                if global_vacancy_index >= _MAX_VACANCIES:
                    log.info(
                        f"Достигнуто максимальное количество вакансий: {_MAX_VACANCIES}"
                    )
                    break

            log.info(
                f"Обработка завершена. Всего обработано вакансий: {total_processed}"
            )

        except Exception as e:
            log.exception(f"❌ Произошла ошибка: {e}")
            timestamp = int(time.time())
            await page.screenshot(path=f"screenshots/error_{timestamp}.png")
            log.info(f"📸 Скриншот ошибки сохранён: error_{timestamp}.png")
        finally:
            timestamp = int(time.time())
            screenshot_path = f"screenshots/{timestamp}.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            log.info(f"📸 Скриншот сохранён: {screenshot_path}")
            await context.close()
            log.info("🔒 Браузер закрыт")

            await close_db()
            log.info("🔒 Соединение с БД закрыто")


if __name__ == "__main__":
    asyncio.run(main())
