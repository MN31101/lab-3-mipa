"""ЛР3: готує чисті таблиці для Tableau Public + контрольні значення.
Запуск: ~/Downloads/dats/venv/bin/python -I prep.py
"""
from pathlib import Path
import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE / "data" / "csv" / "csv"
OUT = HERE / "tableau"
OUT.mkdir(exist_ok=True)
NA = dict(keep_default_na=False, na_values=[""])  # "NA" = Namibia, не пропуск

reg = pd.read_csv(SRC / "registrations.csv", parse_dates=["reg_dt"], **NA)
reg["country_code"] = reg["country_code"].fillna("ZZ")
reg["age_group"] = pd.cut(reg["age"], [17, 24, 34, 44, 54, 120],
                          labels=["18-24", "25-34", "35-44", "45-54", "55+"]).astype(str).replace("nan", "unknown")
reg["platform"] = reg["app"].str.lower()
reg["is_new_user"] = (reg["reg_dt"] >= "2024-04-05").astype(int)
reg["reg_date"] = reg["reg_dt"].dt.date
reg = reg[["user_id", "reg_dt", "reg_date", "is_new_user", "gender", "age", "age_group", "platform", "country_code"]]

cty = pd.read_csv(SRC / "country_info_dict.csv", **NA)
cty = pd.concat([cty, pd.DataFrame({"country_code": ["ZZ"], "country_name": ["Unknown"]})])

pay = pd.read_csv(SRC / "payments.csv", parse_dates=["pay_dt"])
pay["pay_date"] = pay["pay_dt"].dt.date
feat = pd.read_csv(SRC / "feature_type_dict.csv")

ses = pd.read_csv(SRC / "sessions.csv", parse_dates=["session_start_dt"])
ses["session_date"] = ses["session_start_dt"].dt.date
sd = (ses.groupby(["user_id", "session_date"])
         .agg(sessions_cnt=("duration", "size"), duration_sec=("duration", "sum"))
         .reset_index())

for name, df in {"registrations": reg, "country_info_dict": cty, "payments": pay,
                 "feature_type_dict": feat, "sessions_daily": sd}.items():
    df.to_csv(OUT / f"{name}.csv", index=False)
    print(f"{name}: {len(df):,} rows")

with pd.ExcelWriter(OUT / "mipa_lab3.xlsx") as xw:
    for name, df in {"registrations": reg, "country_info_dict": cty, "payments": pay,
                     "feature_type_dict": feat, "sessions_daily": sd}.items():
        df.to_excel(xw, sheet_name=name, index=False)

# ---- контрольні значення для перевірки дашборда (діапазон за замовчуванням) ----
start, end = pd.Timestamp("2024-04-19").date(), pd.Timestamp("2024-05-10").date()
inr = lambda s: (s >= start) & (s <= end)
r = reg[inr(reg.reg_date)]
p = pay[inr(pay.pay_date)]
s = sd[inr(sd.session_date)]
dau = s.groupby("session_date").user_id.nunique()
pm = p.merge(reg, on="user_id")
lines = [
    f"# Контрольні значення ({start} … {end}, усі країни/платформи)", "",
    f"- New users: {r.user_id.nunique():,}",
    f"- Avg DAU: {dau.mean():,.0f}",
    f"- Avg session duration, min: {s.duration_sec.sum() / s.sessions_cnt.sum() / 60:.1f}",
    f"- Sessions per DAU: {s.sessions_cnt.sum() / len(s):.2f}",
    f"- Revenue, $: {p.amount_usd.sum():,.2f}",
    f"- Paying users: {p.user_id.nunique():,}",
    f"- ARPPU, $: {p.amount_usd.sum() / p.user_id.nunique():.2f}",
    f"- Avg check (AVG amount), $: {p.amount_usd.mean():.2f}",
    f"- Payer conversion of new users (paid in range): "
    f"{p[p.user_id.isin(r.user_id)].user_id.nunique() / r.user_id.nunique():.2%}",
    "", "## Revenue by platform", pm.groupby("platform").amount_usd.sum().round(2).sort_values(ascending=False).to_string(),
    "", "## Top-5 countries by revenue",
    pm.merge(cty, on="country_code").groupby("country_name").amount_usd.sum().nlargest(5).round(2).to_string(),
    "", "## New users by platform", r.platform.value_counts().to_string(),
    "", "## Revenue by feature", p.merge(feat, on="feature_type_id").groupby("feature_type_name").amount_usd.sum().round(2).to_string(),
    "", "## Weekly (Mon-start) revenue / new users",
    pd.DataFrame({"revenue": p.groupby(pd.to_datetime(p.pay_date).dt.to_period("W-SUN").dt.start_time).amount_usd.sum().round(2),
                  "new_users": r.groupby(pd.to_datetime(r.reg_date).dt.to_period("W-SUN").dt.start_time).user_id.nunique()}).to_string(),
]
(HERE / "expected_values.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
