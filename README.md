# ЛР3 МІПА — Візуалізація даних у Tableau Public

**Дашборд «Product Health: Acquisition · Engagement · Monetization»**
Педько Микита, ІС-34 · дисципліна «Методи та інструменти продуктової аналітики»

🔗 **Tableau Public:** https://public.tableau.com/app/profile/mykyta.pedko/viz/lab4mipa/ProductHealth
(опція «Show Sheets» увімкнена: кожен аркуш можна переглянути окремо)

![dashboard](screenshots/dashboard.png)

## Що в репозиторії

| Файл | Що це |
|---|---|
| `MIPA_Lab3_Pedko.twbx` | **резервна копія дашборду** (Tableau Packaged Workbook, дані вшиті у файл) — відкривається в Tableau Desktop / Tableau Public без доступу до вихідних даних |
| `prep.py` | підготовка даних для Tableau (pandas): чисті таблиці + агрегація 1,5 млн сесій до рівня «користувач × день» |
| `dashboard_plan.md` | покрокова побудова: relationships, параметри дат, обчислювані поля, аркуші, макет |
| `expected_values.md` | контрольні числа, з якими звірено дашборд |
| `screenshots/` | знімки опублікованого дашборду |

## Дашборд

Період за замовчуванням: **19.04–10.05.2024** (до 18.04 у сесіях логуються лише нові користувачі, тому DAU там штучно занижений).

- **BAN-и:** нові користувачі **112 789**, середній DAU **23 648**, виручка **$81 300**, ARPPU **$11.60**.
- **Acquisition:** реєстрації за днями — зросли з ~3 до ~6 тис. на день.
- **Engagement:** DAU — впав з ~32 до ~12 тис. після 28.04.
- **Monetization:** тижнева виручка за типом підписки (82 % — premium), топ-5 країн за виручкою (Україна і США — 42 %), виручка за платформами (95 % — mobile web).
- **Фільтри** країни й платформи діють на всі аркуші (*All Using This Data Source*); параметри **Start Date / End Date** — глобальний фільтр дати для всіх таблиць.

Таблиці поєднано через **relationships**, а не join: так платежі й сесії агрегуються кожна на своєму рівні й не дублюються (немає подвійного рахунку користувачів і виручки).

## Дані

Датасет курсу (registrations, payments, sessions, country_info_dict, feature_type_dict). Сирі дані в репозиторій не входять — вони вшиті в `.twbx`. Щоб перебудувати таблиці для Tableau: покласти CSV у `data/csv/csv/` і запустити `python prep.py` (pandas) → `tableau/mipa_lab3.xlsx`.
