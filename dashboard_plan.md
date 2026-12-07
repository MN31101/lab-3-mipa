# ЛР3. План дашборда в Tableau Public (покроково)

Дашборд: **«Product Health: Acquisition, Engagement, Monetization»**. Один екран 1200×800.
Дані: `tableau/mipa_lab3.xlsx`, в одному файлі 5 аркушів. Ті самі таблиці лежать окремо як CSV у `tableau/`.
Готує їх `prep.py`. Числа для звірки: `expected_values.md`.

## 0. Що зроблено з даними (`prep.py`) і чому

| Таблиця | Рядків | Зміни відносно сирих даних |
|---|---|---|
| registrations | 202 382 | `reg_date`, `is_new_user` (реєстрація ≥ 05.04.2024), `age_group`, `platform` = app. Код країни `NA` (Намібія) більше не читається як пропуск. 1 пропущений код замінено на `ZZ` |
| country_info_dict | 254 | додано `ZZ = Unknown` |
| payments | 11 330 | додано `pay_date` |
| feature_type_dict | 2 | без змін (premium / vip) |
| sessions_daily | 547 862 | 1,5 млн сесій агреговано до рівня «користувач × день»: `sessions_cnt`, `duration_sec`. Сума тривалостей адитивна, тому середні рахуються точно, а файл у 4 рази менший |

Таблиці `activities`, `activities_aggregated` і `user_split_groups` для цих метрик не потрібні.
`activities` покриває лише 05–18.04, `activities_aggregated` лише 19.04–11.05, A/B-спліт тут не аналізується.

**Важливо про період.** До 18.04 у `sessions` пишуться тільки нові користувачі: DAU ≈ 1,5 тис., з 19.04 ≈ 30 тис.
Це артефакт логування, а не ріст продукту. Тому **діапазон за замовчуванням 19.04.2024–10.05.2024** (повні дні).
11.05 обрізаний, дані закінчуються об 11:05. Пояснення пишемо в текстовому блоці.

## 1. Підключення і relationships

1. public.tableau.com → **Create → Web Authoring** (Tableau Desktop під Linux немає).
   Upload from computer → `mipa_lab3.xlsx`.
2. Першою на полотно перетягнути **registrations**. Це головна таблиця, «довідник» користувачів.
3. Додати relationships (лапки-«noodles», **не join**):
   - registrations — payments: `user_id = user_id`
   - registrations — sessions_daily: `user_id = user_id`
   - registrations — country_info_dict: `country_code = country_code`
   - payments — feature_type_dict: `feature_type_id = feature_type_id`
4. Чому relationships, а не join: при join один користувач × N платежів × M днів сесій дублює рядки.
   Тоді SUM(amount) і COUNT роздуваються. Relationship агрегує кожну таблицю на своєму рівні деталізації, і подвійного рахунку немає.
5. Типи: `reg_date`, `pay_date`, `session_date` мають тип Date. `user_id` перевести в Dimension (Discrete).

## 2. Параметри (глобальний фільтр дати)

Кожна таблиця має свою дату, тому звичайний фільтр по одному полю дати відфільтрував би інші таблиці «по когорті», а не по події.
Робимо два параметри, і кожна метрика сама порівнює з ними свою дату:

- **[Start Date]**: Date, Range, від 2024-04-05 до 2024-05-11, значення **2024-04-19**
- **[End Date]**: Date, Range, від 2024-04-05 до 2024-05-11, значення **2024-05-10**

На дашборді: Show Parameter для обох.

## 3. Calculated fields (копіювати як є)

```
// [Reg In Range]  (boolean)
[reg_date] >= [Start Date] AND [reg_date] <= [End Date]

// [Pay In Range]
[pay_date] >= [Start Date] AND [pay_date] <= [End Date]

// [Session In Range]
[session_date] >= [Start Date] AND [session_date] <= [End Date]

// ---------- Acquisition ----------
// [New Users]
COUNTD(IF [Reg In Range] THEN [user_id] END)

// ---------- Engagement ----------
// [DAU]  (на лінійному графіку по дню session_date)
COUNTD(IF [Session In Range] THEN [user_id (sessions_daily)] END)

// [Avg DAU]  (для BAN: середнє з денних distinct-кількостей; INCLUDE поважає фільтри країни/платформи)
AVG({ INCLUDE [session_date] : COUNTD([user_id (sessions_daily)]) })
//   на аркуші BAN обов'язково фільтр [Session In Range] = True

// [Avg Session Duration, min]
SUM(IF [Session In Range] THEN [duration_sec] END)
/ SUM(IF [Session In Range] THEN [sessions_cnt] END) / 60

// [Sessions per DAU]
SUM(IF [Session In Range] THEN [sessions_cnt] END)
/ COUNT(IF [Session In Range] THEN [user_id (sessions_daily)] END)

// ---------- Monetization ----------
// [Revenue]
SUM(IF [Pay In Range] THEN [amount_usd] END)

// [Paying Users]
COUNTD(IF [Pay In Range] THEN [user_id (payments)] END)

// [ARPPU]
[Revenue] / [Paying Users]

// [Avg Check]  (середній чек: AVG, а не SUM/COUNT вручну)
AVG(IF [Pay In Range] THEN [amount_usd] END)
```

Імена `[user_id (sessions_daily)]` і `[user_id (payments)]` Tableau створює сам, бо поле `user_id` є в кількох таблицях.
У формулах вибирати поле саме з потрібної таблиці.

## 4. Аркуші (sheets)

Кольори: основний **#2F6FDE** (синій), фон білий, решта сіра (#9AA0A6). Шрифт один (Tableau Book), заголовки 14 pt bold, підписи 9 pt.
На всіх аркушах: Format → Lines → Grid Lines None, Borders None, Zero line off.

| # | Аркуш (назва = висновок) | Тип | Rows / Columns / Marks | Фільтр на аркуші |
|---|---|---|---|---|
| 1 | `BAN New Users` | Text | Text: [New Users] | — |
| 2 | `BAN Avg DAU` | Text | Text: [Avg DAU] | [Session In Range] = True |
| 3 | `BAN Revenue` | Text | Text: [Revenue], формат $#,##0 | — |
| 4 | `BAN ARPPU` | Text | Text: [ARPPU], $0.00 | — |
| 5 | **«Нові реєстрації ростуть до ~6 тис./день на початку травня»** | Line | Columns: DAY([reg_date]) continuous, Rows: [New Users] | [Reg In Range] = True |
| 6 | **«DAU падає з ~32 тис. до ~12 тис. після 28.04»** | Line | Columns: DAY([session_date]) continuous, Rows: [DAU], dual axis [Avg Session Duration, min] сірим | [Session In Range] = True |
| 7 | **«Тижнева виручка: пік у тиждень 29.04»** | Line (або bar) | Columns: WEEK([pay_date]), Rows: [Revenue], Color: feature_type_name (premium синій, vip сірий) | [Pay In Range] = True |
| 8 | **«Україна і США дають ~42 % виручки»** | Bar horizontal | Rows: country_name, Columns: [Revenue], Sort desc, Top N = 5 by [Revenue] (Filter → Top) | [Pay In Range] = True |
| 9 | **«Майже вся виручка з mobile web, нативні iOS/Android малі»** | Bar | Rows: platform, Columns: [Revenue], Label: [ARPPU] | [Pay In Range] = True |
| 10 | (опц.) **«Хто платить: конверсія за віком»** | Bar | Columns: age_group, Rows: [Paying Users] / [New Users] (конверсія), формат % | — |

Третя візуалізація «на вибір»: аркуш 7, stacked line/area за типом фічі (premium vs vip).
Він відповідає на питання «з чого складається виручка».
Аркуш 9 одночасно закриває вимогу «iOS vs Android».

Чому ці метрики (текст на дашборд, 3–4 речення):
> **Acquisition — New Users (Count Distinct):** скільки людей приходить. Без притоку немає ні DAU, ні виручки.
> **Engagement — DAU і середня тривалість сесії:** чи повертаються й користуються. DAU, а не кількість сесій, бо одна людина може відкрити застосунок 10 разів.
> **Monetization — Revenue і ARPPU:** скільки заробляємо і скільки приносить один платник. ARPPU відділяє «більше платників» від «дорожчих покупок».
> Період за замовчуванням 19.04–10.05: до 19.04 сесії старих користувачів не логувались.

## 5. Фільтри (керують усіма графіками)

На будь-якому аркуші (наприклад, 5) додати у Filters і Show Filter:

- `country_name` (country_info_dict): Multiple values dropdown
- `platform` (registrations): Single/Multiple values list
- (опц.) `age_group`, `gender`

Для кожного фільтра: ▼ → **Apply to Worksheets → All Using This Data Source**.
Фільтри стоять на вимірах таблиці registrations і довідника країн. Через relationships вони звужують payments і sessions_daily до відповідних користувачів.
Дата керується параметрами [Start Date] / [End Date], тобто теж усіма аркушами одночасно.

## 6. Компонування дашборда (1200×800, Fixed)

```
┌───────────────────────────────────────────────────────────────────────┐
│ Product Health · Apr 19 – May 10, 2024   [Start][End][Country][Platf] │  ← заголовок 20pt + параметри/фільтри
├──────────────┬──────────────┬──────────────┬──────────────────────────┤
│ NEW USERS    │ AVG DAU      │ REVENUE      │ ARPPU                    │  ← BAN 32pt синім, підпис 9pt сірим
│ 112 789      │ 23 648       │ $81 300      │ $11.60                   │
├──────────────┴──────────────┼──────────────┴──────────────────────────┤
│ 5  Нові реєстрації (line)   │ 6  DAU + тривалість сесії (line)        │
├─────────────────────────────┼──────────────┬──────────────────────────┤
│ 7  Тижнева виручка (line)   │ 8 Топ-5 країн│ 9 Платформи (bar)        │
├─────────────────────────────┴──────────────┴──────────────────────────┤
│ «Чому ці метрики» — Text object, 10pt                                 │
└───────────────────────────────────────────────────────────────────────┘
```

Tiled-контейнери, inner padding 8 px. Легенду кольору показувати тільки на аркуші 7. Title аркушів увімкнений, назва = висновок.

## 7. Перевірка перед публікацією

1. Порівняти BAN і бари з `expected_values.md` (діапазон 19.04–10.05, без фільтрів):
   New users 112 789 · Avg DAU 23 648 · Revenue $81 300.01 · Paying users 7 009 · ARPPU $11.60 · Avg check $8.13.
   Якщо Revenue вийшов більший, десь утворився join замість relationship.
2. Обрати Country = Ukraine. Мають змінитися всі графіки, а Revenue на BAN має дорівнювати бару Ukraine на аркуші 8 ($19 648.73).
3. Змінити Start Date → BAN і лінії мають перерахуватися.

## 8. Публікація і здача

1. File → **Save to Tableau Public** (назва: `MIPA Lab3 Pedko`).
2. На сторінці viz → ⚙ Settings → увімкнути **Show Sheets** (Show workbook sheets as tabs). Перевірити, що профіль/viz **Public**, а не Hidden.
3. Download → **Tableau Workbook (.twbx)** → покласти в GitHub-репозиторій разом із `prep.py`, `dashboard_plan.md`, `expected_values.md`.
4. Посилання на viz і репозиторій здати в Moodle/Classroom.
