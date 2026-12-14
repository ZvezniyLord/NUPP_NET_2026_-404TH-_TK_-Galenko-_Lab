# Лабораторна робота №5

Реєстрація, автентифікація та авторизація засобами ASP.NET Core Identity.

MusicContest.REST використовує .NET 8, EF Core та SQLite. Контекст успадковує IdentityDbContext<ContestUser>, а окрема міграція додає сім таблиць Identity до бази попередньої лабораторної.

## Запуск на комп'ютері

| Система | Файл |
|---|---|
| Windows | [START_LAB5.bat](../START_LAB5.bat) |
| MacBook (macOS) | [START_LAB5_MAC.command](../START_LAB5_MAC.command) |

Сценарії встановлюють відсутній SDK .NET 8, відновлюють залежності, збирають рішення та запускають MVC і REST API. На MacBook за потреби виконайте `chmod +x START_LAB5_MAC.command`, потім `./START_LAB5_MAC.command`. Для першого встановлення потрібен інтернет.

MVC: http://127.0.0.1:5085/

Swagger: http://127.0.0.1:5084/swagger

MVC залишено демонстраційною сторінкою ЛР4. Захист у ЛР5 застосовано до REST API.

## Ролі та маршрути

| Маршрут | Доступ |
|---|---|
| GET /api/songs, GET /api/songs/{id} | Усі |
| POST /register, POST /login, POST /refresh | Відкриті маршрути Identity |
| GET /api/account/me | Користувач із токеном |
| GET /api/performances, GET /api/performances/{id} | Participant, Jury, Administrator |
| POST /api/performances/submit | Participant: власний виступ, початкова оцінка 0 |
| PUT /api/performances/{id}/score | Jury, Administrator: оцінка і стан завершення |
| POST, PUT, DELETE /api/songs | Administrator |
| POST, PUT, DELETE /api/performances (основні CRUD-маршрути) | Administrator |

Роль Participant призначається автоматично при реєстрації. Користувач не може передати собі іншу роль в JSON. Учасник не вибирає ідентифікатор чужого профілю та не виставляє собі оцінку. Його профіль створюється під час першого подання виступу і прив'язується до облікового запису.

## Демонстрація Swagger

1. Виконати POST /register із власною навчальною електронною адресою і паролем від 10 символів, який містить великі та малі літери, цифру й спеціальний символ.
2. Виконати POST /login?useCookies=false із тими самими даними. Отримати accessToken.
3. Натиснути Authorize у Swagger та вставити accessToken без префікса Bearer. Swagger додає заголовок Authorization.
4. Виконати GET /api/account/me. У відповіді має бути Participant.
5. Виконати POST /api/performances/submit із stageName і songDatabaseId (наприклад 1 у демонстраційній базі).
6. Спробувати POST /api/songs або PUT /api/performances/{id}/score. Для Participant має бути 403.
7. Видалити токен у Swagger та виконати GET /api/performances. Очікується 401.

Приклад реєстрації та входу (замінити адресу і пароль на власні):

```json
{
  "email": "student@example.test",
  "password": "ReplaceMe!123"
}
```

## Підготовка облікових записів журі й адміністратора

Привілейовані ролі не доступні при самореєстрації. Сервер створює відповідні облікові записи лише за наявності змінних середовища оператора. Задайте різні паролі для двох облікових записів, не записуйте їх у Git.

Змінні:
- IdentitySeed__JuryEmail
- IdentitySeed__JuryPassword
- IdentitySeed__AdministratorEmail
- IdentitySeed__AdministratorPassword

У PowerShell перед запуском BAT можна встановити їх командою `$env:IdentitySeed__JuryEmail = 'jury@example.test'` та аналогічно для інших змінних. Паролі вводяться локально, без запису до репозиторію. На macOS використовуйте `export IdentitySeed__JuryEmail='jury@example.test'` і аналогічні команди в Terminal, з якого запускаєте .command.

Якщо запис із заданою адресою вже належить іншій ролі, сервер не підвищує його права. Для перевірки використовуйте нові тестові адреси або власну окрему навчальну базу. Змінна MUSICCONTEST_DB_PATH задає шлях до окремої SQLite-бази.

## Автоматична перевірка

GitHub Actions запускає збірку, модульні та регресійні тести, створює окрему SQLite-базу і виконує реальні HTTP-запити до REST API. Скрипт перевіряє не лише статуси, а й ролі, початкову оцінку виступу, результат оцінювання та відсутність видалених даних.

- [HTTP-перевірки](../scripts/check_lab5_api.py)
- [Генератор PDF](../scripts/generate_lab5_report.py)
- [Workflow](../.github/workflows/lab5.yml)
- [Відповіді на контрольні запитання](LAB5_CONTROL_QUESTIONS.md)

PDF Lab5_Report.pdf і Lab5_http_results.json створюються тільки після успішного фактичного виконання запитів. Значення токенів і паролів у звіті приховуються.

## Додаткове завдання

Хмарне розгортання потребує окремого доступу до хостингового акаунта. Публічного URL та скриншотів хмарної інфраструктури наразі немає; це завдання не позначено як виконане. Для розгортання потрібні HTTPS, постійне сховище SQLite, постійне сховище ключів ASP.NET Core Data Protection і захищені параметри середовища. Не використовуйте локальні демонстраційні облікові записи в публічному середовищі.
