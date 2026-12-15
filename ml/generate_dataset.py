# =====================================================================
# SMART COLLEGE CANTEEN DATASET GENERATOR  (fixed)
# Output: smart_canteen_dataset.csv  (exactly 40,000 rows, 2024-2025)
# =====================================================================
import numpy as np
import pandas as pd

SEED = 2024
rng = np.random.default_rng(SEED)

START = pd.Timestamp("2024-01-01")
END   = pd.Timestamp("2025-12-31")
DATES = pd.date_range(START, END, freq="D")
NDAYS = len(DATES)
assert NDAYS == 731, NDAYS

REF_ATT = 3800.0          # reference campus attendance for base_units
N_ROWS  = 40000

# ---------------------------------------------------------------------
# 1. HOLIDAYS
# ---------------------------------------------------------------------
HOL = {}
def _h(d, n): HOL[pd.Timestamp(d)] = n

for d, n in [
    ("2024-01-01","New Year Day"),        ("2024-01-15","Pongal"),
    ("2024-01-26","Republic Day"),        ("2024-03-08","Maha Shivaratri"),
    ("2024-03-25","Holi"),                ("2024-03-29","Good Friday"),
    ("2024-04-11","Id-ul-Fitr"),          ("2024-04-17","Ram Navami"),
    ("2024-05-01","May Day"),             ("2024-06-17","Bakrid"),
    ("2024-07-17","Muharram"),            ("2024-08-15","Independence Day"),
    ("2024-08-26","Janmashtami"),         ("2024-09-12","Founders Day"),
    ("2024-09-16","Milad-un-Nabi"),       ("2024-10-02","Gandhi Jayanti"),
    ("2024-10-12","Dussehra"),            ("2024-10-31","Diwali"),
    ("2024-11-01","Diwali Holiday"),      ("2024-11-15","Guru Nanak Jayanti"),
    ("2024-12-25","Christmas"),
    ("2025-01-01","New Year Day"),        ("2025-01-14","Pongal"),
    ("2025-01-26","Republic Day"),        ("2025-02-26","Maha Shivaratri"),
    ("2025-03-14","Holi"),                ("2025-03-31","Id-ul-Fitr"),
    ("2025-04-06","Ram Navami"),          ("2025-05-01","May Day"),
    ("2025-06-07","Bakrid"),              ("2025-07-06","Muharram"),
    ("2025-08-15","Independence Day"),    ("2025-08-16","Janmashtami"),
    ("2025-09-05","Milad-un-Nabi"),       ("2025-09-12","Founders Day"),
    ("2025-10-02","Gandhi Jayanti / Dussehra"),
    ("2025-10-20","Diwali"),              ("2025-10-21","Diwali Holiday"),
    ("2025-11-05","Guru Nanak Jayanti"),  ("2025-12-25","Christmas"),
]:
    _h(d, n)

# ---------------------------------------------------------------------
# 2. EXAM PERIODS / EVENTS / PLACEMENTS
# ---------------------------------------------------------------------
EXAM_DATES = set()
for s, e in [
    ("2024-03-04","2024-03-09"), ("2024-05-06","2024-05-18"),
    ("2024-09-09","2024-09-14"), ("2024-11-18","2024-11-30"),
    ("2025-03-03","2025-03-08"), ("2025-05-05","2025-05-17"),
    ("2025-09-08","2025-09-13"), ("2025-11-17","2025-11-29"),
]:
    EXAM_DATES |= set(pd.date_range(s, e))

EVENT_ROWS = []
def _ev(d0, d1, etype, ename, cul=0, tech=0, sport=0):
    for d in pd.date_range(d0, d1):
        EVENT_ROWS.append(dict(date=d, event_type=etype, event_name=ename,
                               is_cultural_event=cul, is_technical_event=tech,
                               is_sports_event=sport))

_ev("2024-02-22","2024-02-24","Cultural Fest","Rhythm Cultural Fest",cul=1)
_ev("2025-02-20","2025-02-22","Cultural Fest","Rhythm Cultural Fest",cul=1)
_ev("2024-10-10","2024-10-12","Technical Fest","Innovate Tech Fest",tech=1)
_ev("2025-10-09","2025-10-11","Technical Fest","Innovate Tech Fest",tech=1)
_ev("2024-11-08","2024-11-10","Sports Meet","Spardha Sports Meet",sport=1)
_ev("2025-11-07","2025-11-09","Sports Meet","Spardha Sports Meet",sport=1)

# random workshops / seminars on working weekdays
_workdays = [d for d in DATES if d.day_of_week < 5 and d not in HOL]
for y in (2024, 2025):
    pool = [d for d in _workdays if d.year == y]
    pick = rng.choice(len(pool), size=22, replace=False)
    for i in pick:
        _ev(pool[i], pool[i], "Workshop", "Technical Workshop / Seminar", tech=1)

EVENTS = pd.DataFrame(EVENT_ROWS)

# --- collapse to one row per date (fix: overlapping fests + workshops) ---
EVENTS = (
    EVENTS.groupby("date", as_index=False)
          .agg({
              "event_type":         lambda s: " + ".join(sorted(set(s))),
              "event_name":         lambda s: " | ".join(dict.fromkeys(s)),
              "is_cultural_event":  "max",
              "is_technical_event": "max",
              "is_sports_event":    "max",
          })
)
assert EVENTS["date"].is_unique

# placement drives
PLACE_DAYS = set()
for y in (2024, 2025):
    pool = [d for d in DATES if d.year == y and d.day_of_week < 5 and d not in HOL
            and d.month in (1, 2, 8, 9, 10)]
    pick = rng.choice(len(pool), size=20, replace=False)
    PLACE_DAYS |= {pool[i] for i in pick}

# ---------------------------------------------------------------------
# 3. CALENDAR / DAY-LEVEL TABLE
# ---------------------------------------------------------------------
day = pd.DataFrame({"date": DATES})
day["day"]          = DATES.day
day["day_of_week"]  = DATES.day_name()
day["dow_num"]      = DATES.day_of_week
day["week_number"]  = DATES.isocalendar().week.values.astype(int)
day["month"]        = DATES.month
day["year"]         = DATES.year
day["is_weekend"]   = (day["dow_num"] >= 5).astype(int)
day["is_holiday"]   = DATES.isin(list(HOL.keys())).astype(int)
day["holiday_name"] = [HOL.get(d, "None") for d in DATES]

# working Saturdays = 1st, 3rd, 5th Saturday of month
sat_ord = np.zeros(NDAYS, dtype=int)
for i, d in enumerate(DATES):
    if d.day_of_week == 5:
        sat_ord[i] = (d.day - 1) // 7 + 1
day["is_working_saturday"] = ((day["dow_num"] == 5) & np.isin(sat_ord, [1, 3, 5])).astype(int)
day["is_working_day"] = (
    (day["is_holiday"] == 0) & (day["dow_num"] != 6) &
    ((day["dow_num"] != 5) | (day["is_working_saturday"] == 1))
).astype(int)

def _semester(d):
    if d.month <= 5:  return f"Even {d.year-1}-{str(d.year)[2:]}"
    if d.month <= 7:  return "Summer Break"
    return f"Odd {d.year}-{str(d.year+1)[2:]}"
day["semester"] = [_semester(d) for d in DATES]

day["is_exam_day"] = DATES.isin(list(EXAM_DATES)).astype(int)
day["is_placement_day"] = DATES.isin(list(PLACE_DAYS)).astype(int)

day = day.merge(EVENTS, on="date", how="left")
assert len(day) == NDAYS, f"day table has {len(day)} rows, expected {NDAYS}"

for c in ["is_cultural_event", "is_technical_event", "is_sports_event"]:
    day[c] = day[c].fillna(0).astype(int)
day["event_type"] = day["event_type"].fillna("None")
day["event_name"] = day["event_name"].fillna("None")

def _day_type(r):
    if r.is_holiday:            return "Holiday"
    if r.is_exam_day:           return "Exam Day"
    if r.is_cultural_event or r.is_technical_event or r.is_sports_event: return "Event Day"
    if r.is_placement_day:      return "Placement Day"
    if r.semester == "Summer Break": return "Vacation"
    if not r.is_working_day:    return "Weekend"
    return "Working Day"
day["day_type"] = day.apply(_day_type, axis=1)

# ---------------------------------------------------------------------
# 4. WEATHER
# ---------------------------------------------------------------------
M_TEMP = {1:21,2:24,3:29,4:33,5:35,6:31,7:29,8:28,9:28,10:27,11:23,12:20}
M_HUM  = {1:62,2:55,3:48,4:45,5:50,6:72,7:82,8:84,9:80,10:72,11:68,12:65}
M_RAIN = {1:.04,2:.05,3:.07,4:.10,5:.15,6:.45,7:.62,8:.60,9:.50,10:.32,11:.18,12:.07}

temp = np.array([M_TEMP[m] for m in DATES.month], float) + rng.normal(0, 2.4, NDAYS)
hum  = np.array([M_HUM[m]  for m in DATES.month], float) + rng.normal(0, 6.0, NDAYS)
rain_p = np.array([M_RAIN[m] for m in DATES.month], float)
rainfall = np.where(rng.random(NDAYS) < rain_p, rng.gamma(2.0, 5.0, NDAYS), 0.0)

temp = temp - np.where(rainfall > 5, 3.0, 0.0)
hum  = np.clip(hum + np.where(rainfall > 0, 10.0, 0.0), 20, 99)
temp = np.round(np.clip(temp, 8, 45), 1)
hum  = np.round(hum, 1)
rainfall = np.round(rainfall, 1)

def _wcond(r, h):
    if r > 20:  return "Heavy Rain"
    if r > 7:   return "Moderate Rain"
    if r > 0.5: return "Light Rain"
    if h > 75:  return "Cloudy"
    if h > 60:  return "Partly Cloudy"
    return "Clear"
day["temperature"]       = temp
day["humidity"]          = hum
day["rainfall"]          = rainfall
day["weather_condition"] = [_wcond(r, h) for r, h in zip(rainfall, hum)]

def _season(m):
    if m in (12, 1, 2): return "Winter"
    if m in (3, 4, 5):  return "Summer"
    if m in (6, 7, 8, 9): return "Monsoon"
    return "Post-Monsoon"
day["season"] = [_season(m) for m in DATES.month]

# ---------------------------------------------------------------------
# 5. ATTENDANCE
# ---------------------------------------------------------------------
exp_stud = np.zeros(NDAYS)
for i, d in enumerate(DATES):
    dow = d.day_of_week
    r = day.iloc[i]
    if r.is_holiday:                                   base = 220.0
    elif dow == 6:                                     base = 210.0
    elif dow == 5:                                     base = 3300.0 if r.is_working_saturday else 200.0
    elif r.semester == "Summer Break":                 base = 750.0
    else:                                              base = {0:4200.,1:4180.,2:4150.,3:4100.,4:3950.}[dow]
    if r.is_cultural_event: base *= 1.12
    if r.is_technical_event: base *= 1.05
    if r.is_sports_event:    base *= 1.06
    exp_stud[i] = base

wfac = np.ones(NDAYS)
wfac *= np.where(rainfall > 15, 0.72, np.where(rainfall > 5, 0.88, 1.0))
wfac *= np.where(temp > 40, 0.93, 1.0)

act_stud = np.round(np.clip(exp_stud * wfac * rng.lognormal(0, 0.05, NDAYS), 0, 5200))
exp_staff = np.where(day["is_working_day"].values == 1, 340.0, 35.0)
act_staff = np.round(exp_staff * rng.lognormal(0, 0.04, NDAYS))

day["expected_student_attendance"] = np.round(exp_stud).astype(int)
day["actual_student_attendance"]   = act_stud.astype(int)
day["staff_attendance"]            = act_staff.astype(int)
day["total_campus_attendance"]     = (act_stud + act_staff).astype(int)

# ---------------------------------------------------------------------
# 6. FOOD MASTER (62 items)
# ---------------------------------------------------------------------
F = [
 ("Idli","Breakfast","South Indian","breakfast",25,12,5,4,9.1,-0.04,0.02,220),
 ("Masala Dosa","Breakfast","South Indian","breakfast",45,20,8,3,8.8,-0.02,0.02,180),
 ("Plain Dosa","Breakfast","South Indian","breakfast",35,14,7,3,8.0,-0.02,0.02,120),
 ("Poha","Breakfast","North Indian","breakfast",25,10,6,5,7.6,-0.05,0.02,110),
 ("Upma","Breakfast","South Indian","breakfast",25,10,6,5,7.0,-0.05,0.02,90),
 ("Medu Vada","Breakfast","South Indian","breakfast",20,9,6,4,8.2,0.02,0.06,140),
 ("Puri Bhaji","Breakfast","North Indian","breakfast",40,18,10,4,7.8,0.00,0.03,100),
 ("Aloo Paratha","Breakfast","North Indian","breakfast",40,17,9,5,8.1,0.00,0.03,120),
 ("Bread Butter Toast","Breakfast","Continental","breakfast",20,7,3,6,6.8,-0.02,0.00,80),
 ("Omelette","Breakfast","Continental","breakfast",35,15,6,2,7.9,0.00,0.02,110),
 ("Boiled Egg","Breakfast","Continental","breakfast",15,7,5,6,7.2,-0.03,0.01,90),
 ("Pongal","Breakfast","South Indian","breakfast",30,13,8,4,7.5,-0.04,0.02,100),
 ("Uttapam","Breakfast","South Indian","breakfast",35,15,8,3,7.1,-0.02,0.02,85),
 ("Veg Sandwich","Breakfast","Continental","breakfast",35,15,5,6,7.7,-0.02,0.00,130),
 ("Cornflakes with Milk","Breakfast","Continental","breakfast",30,13,2,12,6.5,-0.06,0.00,70),
 ("Chole Bhature","Breakfast","North Indian","breakfast",60,27,12,4,8.4,0.01,0.04,140),
 ("Veg Thali","Main Course","Indian","lunch",80,36,15,3,9.3,0.00,0.02,300),
 ("Non-Veg Thali","Main Course","Indian","lunch",130,62,20,3,8.6,0.00,0.02,180),
 ("Rice and Dal","Rice","Indian","lunch",50,21,12,3,8.4,-0.02,0.02,200),
 ("Rajma Chawal","Rice","North Indian","lunch",70,30,14,3,8.2,-0.01,0.02,150),
 ("Curd Rice","Rice","South Indian","lunch",45,18,8,4,7.6,-0.10,0.01,120),
 ("Lemon Rice","Rice","South Indian","lunch",40,16,8,4,7.4,-0.06,0.01,100),
 ("Veg Biryani","Biryani","Indian","lunch",90,40,18,4,8.7,0.00,0.03,200),
 ("Chicken Biryani","Biryani","Indian","lunch",150,72,22,3,9.2,0.00,0.03,280),
 ("Egg Curry with Rice","Main Course","Indian","lunch",90,40,16,3,7.9,0.00,0.02,150),
 ("Paneer Butter Masala with Roti","Main Course","North Indian","lunch",120,55,18,3,8.5,0.00,0.02,170),
 ("Chapati with Sabzi","Main Course","Indian","lunch",50,21,10,4,8.0,-0.01,0.02,130),
 ("Veg Fried Rice","Rice","Indo-Chinese","lunch",70,30,12,3,8.1,0.00,0.02,160),
 ("Veg Noodles","Noodles","Indo-Chinese","lunch",65,28,11,3,8.0,0.00,0.02,140),
 ("Chole Rice","Rice","North Indian","lunch",60,25,12,3,7.8,-0.01,0.02,120),
 ("Sambar Rice","Rice","South Indian","lunch",45,18,9,4,7.5,-0.05,0.02,110),
 ("Dal Makhani with Rice","Main Course","North Indian","lunch",85,38,16,3,8.1,0.00,0.02,140),
 ("Fish Curry Rice","Main Course","Coastal","lunch",140,66,20,3,7.7,0.00,0.02,160),
 ("Veg Pulao","Rice","Indian","lunch",65,28,13,3,7.9,-0.01,0.02,130),
 ("Samosa","Snack","Indian","snacks",15,6,6,6,9.4,0.03,0.10,320),
 ("Vada Pav","Snack","Indian","snacks",20,8,6,5,9.2,0.03,0.10,280),
 ("Pani Puri","Chaat","Indian","snacks",30,12,7,2,8.9,0.05,0.05,240),
 ("Bhel Puri","Chaat","Indian","snacks",30,12,6,2,8.4,0.04,0.04,200),
 ("Masala Vada","Snack","South Indian","snacks",15,6,7,4,7.8,0.02,0.08,150),
 ("Veg Puff","Bakery","Indian","snacks",20,8,3,8,8.1,0.02,0.06,180),
 ("Chicken Puff","Bakery","Indian","snacks",35,16,3,8,7.9,0.02,0.06,140),
 ("French Fries","Fast Food","Continental","snacks",60,26,9,1,8.6,0.03,0.05,190),
 ("Veg Burger","Fast Food","Continental","snacks",70,32,8,2,8.3,0.02,0.04,160),
 ("Chicken Burger","Fast Food","Continental","snacks",95,45,10,2,8.0,0.02,0.04,140),
 ("Pizza Slice","Fast Food","Italian","snacks",80,36,10,3,8.2,0.02,0.03,150),
 ("Grilled Sandwich","Fast Food","Continental","snacks",50,22,8,3,7.9,0.01,0.03,130),
 ("Maggi Noodles","Fast Food","Indo-Chinese","snacks",40,16,7,3,8.8,0.04,0.06,220),
 ("Onion Pakora","Snack","Indian","snacks",20,8,7,4,8.0,0.02,0.10,160),
 ("Vegetable Cutlet","Snack","Indian","snacks",25,10,8,4,7.5,0.02,0.07,120),
 ("Spring Roll","Snack","Indo-Chinese","snacks",45,20,9,3,7.7,0.02,0.04,130),
 ("Tea","Beverage","Indian","beverages",12,4,4,2,9.5,-0.30,0.10,420),
 ("Coffee","Beverage","Indian","beverages",20,8,4,2,9.0,-0.28,0.09,300),
 ("Filter Coffee","Beverage","South Indian","beverages",25,10,5,2,8.3,-0.28,0.08,220),
 ("Cold Coffee","Beverage","Continental","beverages",60,27,6,3,8.1,0.34,-0.12,130),
 ("Masala Chai","Beverage","Indian","beverages",15,5,5,2,8.9,-0.32,0.11,280),
 ("Fresh Lime Soda","Beverage","Indian","beverages",30,12,4,2,8.2,0.36,-0.12,180),
 ("Buttermilk","Beverage","South Indian","beverages",20,8,4,3,7.9,0.30,-0.10,200),
 ("Mango Lassi","Beverage","North Indian","beverages",45,20,5,3,7.8,0.32,-0.10,120),
 ("Soft Drink","Beverage","Continental","beverages",25,10,1,12,8.5,0.35,-0.13,250),
 ("Packaged Water","Beverage","Continental","beverages",15,6,1,24,8.7,0.38,-0.15,380),
 ("Fruit Juice","Beverage","Continental","beverages",40,18,4,4,7.9,0.33,-0.11,160),
 ("Milkshake","Beverage","Continental","beverages",60,27,6,3,7.8,0.32,-0.10,140),
]
foods = pd.DataFrame(F, columns=["food_name","food_category","cuisine","meal_slot",
                                 "base_price","preparation_cost","preparation_time_minutes",
                                 "shelf_life_hours","food_popularity_score",
                                 "temp_sens","rain_sens","base_units"])
foods.insert(0, "food_id", [f"F{i:03d}" for i in range(1, len(foods)+1)])
assert len(foods) >= 50

SPECIALS = {"Chicken Biryani":2, "Veg Biryani":4, "Fish Curry Rice":4,
            "Paneer Butter Masala with Roti":2, "Chole Bhature":5, "Samosa":4,
            "Pizza Slice":2, "Vada Pav":3, "Masala Dosa":5, "Mango Lassi":0,
            "Chicken Puff":3, "Milkshake":1}
foods["special_dow"] = foods["food_name"].map(SPECIALS).fillna(-1).astype(int)

# per-item inventory parameters
n_f = len(foods)
foods["ing_per_unit"]   = np.round(rng.uniform(0.05, 0.45, n_f), 3)
foods["unit_cost_kg"]   = np.round(rng.uniform(40, 320, n_f), 1)
foods["ingredient_count"] = rng.integers(4, 13, n_f)
foods["supplier_id"]    = [f"S{int(x):02d}" for x in rng.integers(1, 13, n_f)]
foods["base_waste_rate"] = np.round(rng.uniform(0.004, 0.020, n_f), 4)
foods["items_per_customer"] = np.round(rng.uniform(1.00, 1.50, n_f), 2)

# ---------------------------------------------------------------------
# 7. FULL GRID  (date x food) = 731 x 62 = 45,322
# ---------------------------------------------------------------------
grid = pd.MultiIndex.from_product([DATES, sorted(foods["food_id"])],
                                  names=["date", "food_id"]).to_frame(index=False)
grid = grid.merge(day, on="date", how="left").merge(foods, on="food_id", how="left")
grid = grid.sort_values(["date", "food_id"]).reset_index(drop=True)

# ---- price with inflation -------------------------------------------
infl = np.where(grid["year"].values == 2024, 1.00, 1.06)
grid["selling_price"]    = np.round(grid["base_price"].values * infl).astype(int)
grid["preparation_cost"] = np.round(grid["preparation_cost"].values * infl, 2)
grid["unit_cost_kg"]     = np.round(grid["unit_cost_kg"].values * infl, 2)

# ---- discount --------------------------------------------------------
fest = grid["is_holiday"].values == 1
rainy = grid["rainfall"].values > 5
disc = np.where(fest,
                rng.choice([0,5,10,15], size=len(grid), p=[.30,.30,.25,.15]),
                np.where(rainy,
                         rng.choice([0,5,10], size=len(grid), p=[.50,.30,.20]),
                         rng.choice([0,5,10], size=len(grid), p=[.85,.10,.05])))
grid["discount_percentage"] = disc
eff_price = grid["selling_price"].values * (1 - grid["discount_percentage"].values / 100.0)

# ---- demand multipliers ---------------------------------------------
att  = grid["total_campus_attendance"].values
dow_m = np.array([1.03, 1.00, 1.01, 1.00, 0.96, 0.95, 0.93])
mult = ((att / REF_ATT) ** 0.85) * dow_m[grid["dow_num"].values]

T = grid["temperature"].values
R = grid["rainfall"].values
wmult = 1 + grid["temp_sens"].values * (T - 27) / 12 + grid["rain_sens"].values * (R / 8)
mult *= np.clip(wmult, 0.55, 1.90)

emult = np.ones(len(grid))
slot = grid["meal_slot"]
emult *= np.where(grid["is_cultural_event"].values == 1,
                  slot.map({"breakfast":0.92,"lunch":1.18,"snacks":1.30,"beverages":1.32}).values, 1.0)
emult *= np.where(grid["is_technical_event"].values == 1,
                  slot.map({"breakfast":0.95,"lunch":1.02,"snacks":1.15,"beverages":1.16}).values, 1.0)
emult *= np.where(grid["is_sports_event"].values == 1,
                  slot.map({"breakfast":1.00,"lunch":1.05,"snacks":1.14,"beverages":1.20}).values, 1.0)
emult *= np.where(grid["is_exam_day"].values == 1,
                  slot.map({"breakfast":0.85,"lunch":0.88,"snacks":1.12,"beverages":1.10}).values, 1.0)
emult *= np.where(grid["is_placement_day"].values == 1,
                  slot.map({"breakfast":0.95,"lunch":0.95,"snacks":1.06,"beverages":1.08}).values, 1.0)
mult *= emult

# weekly "special day" boost (e.g. Wednesday biryani)
sp = grid["special_dow"].values
mult *= np.where((sp >= 0) & (sp == grid["dow_num"].values), 1.55, 1.0)

# price elasticity
mult *= np.exp(-1.1 * (eff_price / grid["base_price"].values - 1.0))

lam = np.clip(grid["base_units"].values * mult, 0.5, None)

# ---- true demand -----------------------------------------------------
grid["true_demand"] = np.maximum(0, np.round(lam * rng.lognormal(0, 0.20, len(grid)))).astype(int)

# ---- preparation (forecast made with *expected* attendance) ----------
lam_exp = np.clip(
    grid["base_units"].values *
    ((grid["expected_student_attendance"].values + 340.0) / REF_ATT) ** 0.85 *
    dow_m[grid["dow_num"].values] * np.clip(wmult, 0.55, 1.90) * emult *
    np.where((sp >= 0) & (sp == grid["dow_num"].values), 1.55, 1.0) *
    np.exp(-1.1 * (eff_price / grid["base_price"].values - 1.0)),
    0.5, None)

grid["units_prepared"] = np.maximum(
    0, np.round(lam_exp * 1.18 * rng.lognormal(0, 0.10, len(grid)))).astype(int)

# ---- sales -----------------------------------------------------------
grid["units_sold"]       = np.minimum(grid["true_demand"].values, grid["units_prepared"].values)
grid["leftover_quantity"] = grid["units_prepared"].values - grid["units_sold"].values
grid["stockout_flag"]    = (grid["true_demand"].values > grid["units_prepared"].values).astype(int)

ipc = grid["items_per_customer"].values * rng.lognormal(0, 0.04, len(grid))
grid["customer_count"] = np.maximum(0, np.round(grid["units_sold"].values / ipc)).astype(int)

grid["revenue"] = np.round(grid["units_sold"].values * eff_price, 2)
grid["total_preparation_cost"] = np.round(grid["units_prepared"].values * grid["preparation_cost"].values, 2)
grid["estimated_waste_cost"]   = np.round(grid["leftover_quantity"].values * grid["preparation_cost"].values, 2)
grid["profit"] = np.round(grid["revenue"].values - grid["total_preparation_cost"].values, 2)

# ---------------------------------------------------------------------
# 8. HISTORICAL DEMAND FEATURES (chronological, per food item)
# ---------------------------------------------------------------------
items_sorted = sorted(foods["food_id"])
us_df  = pd.DataFrame(grid["units_sold"].values.reshape(NDAYS, n_f), index=DATES, columns=items_sorted)
past   = us_df.shift(1)                      # strictly previous days only

prev_day_df = past.ffill()
prev7_df    = past.rolling(7,  min_periods=1).mean()
prev30_df   = past.rolling(30, min_periods=1).mean()

wk = DATES.to_period("W")
prev_week_total = us_df.groupby(wk).sum().shift(1).reindex(wk)
mo = DATES.to_period("M")
prev_month_total = us_df.groupby(mo).sum().shift(1).reindex(mo)

# fallbacks for the very first days
prior = foods.set_index("food_id").loc[items_sorted, "base_units"].values
prev_day_df  = prev_day_df.fillna(pd.Series(prior * 0.75, index=items_sorted))
prev7_df     = prev7_df.fillna(pd.Series(prior * 0.75, index=items_sorted))
prev30_df    = prev30_df.fillna(pd.Series(prior * 0.75, index=items_sorted))
prev_week_total  = prev_week_total.fillna(pd.Series(prior * 7,  index=items_sorted))
prev_month_total = prev_month_total.fillna(pd.Series(prior * 30, index=items_sorted))

grid["previous_day_demand"]            = np.round(prev_day_df.values.reshape(-1), 2)
grid["previous_7_day_average_demand"]  = np.round(prev7_df.values.reshape(-1), 2)
grid["previous_30_day_average_demand"] = np.round(prev30_df.values.reshape(-1), 2)
grid["previous_week_demand"]           = np.round(prev_week_total.values.reshape(-1), 2)
grid["previous_month_demand"]          = np.round(prev_month_total.values.reshape(-1), 2)

# ---------------------------------------------------------------------
# 9. INVENTORY CHAIN (sequential per food item)
# ---------------------------------------------------------------------
prep_arr = grid["units_prepared"].values.reshape(NDAYS, n_f).astype(float)
ing      = foods.set_index("food_id").loc[items_sorted, "ing_per_unit"].values
ucost    = foods.set_index("food_id").loc[items_sorted, "unit_cost_kg"].values
wrate    = foods.set_index("food_id").loc[items_sorted, "base_waste_rate"].values
bunits   = foods.set_index("food_id").loc[items_sorted, "base_units"].values

consumed = prep_arr * ing
daily_target  = bunits * ing * 7.0
reorder_point = bunits * ing * 2.0
min_stock     = np.round(bunits * ing * 1.5, 2)

wf = np.where(grid["temperature"].values.reshape(NDAYS, n_f) > 32, 1.30, 1.0)
wf = wf * np.where(grid["humidity"].values.reshape(NDAYS, n_f) > 80, 1.30, 1.0)
waste_rate = wrate * wf

stock    = daily_target * rng.uniform(0.8, 1.2, n_f)
opening  = np.zeros((NDAYS, n_f))
purch    = np.zeros((NDAYS, n_f))
closing  = np.zeros((NDAYS, n_f))
wastage  = np.zeros((NDAYS, n_f))

for d in range(NDAYS):
    opening[d] = stock
    w = stock * waste_rate[d]
    after = stock - consumed[d] - w
    buy = np.where(after < reorder_point, np.maximum(0.0, daily_target - after), 0.0)
    buy = np.round(buy, 1)
    purch[d]   = buy
    wastage[d] = w
    closing[d] = np.maximum(after + buy, 0.0)
    stock = closing[d]

grid["ingredient_count"]    = np.tile(foods.set_index("food_id").loc[items_sorted, "ingredient_count"].values, NDAYS)
grid["opening_stock"]       = np.round(opening.reshape(-1), 2)
grid["purchased_quantity"]  = np.round(purch.reshape(-1), 2)
grid["consumed_quantity"]   = np.round(consumed.reshape(-1), 2)
grid["closing_stock"]       = np.round(closing.reshape(-1), 2)
grid["minimum_stock_level"] = np.tile(min_stock, NDAYS)
grid["inventory_wastage"]   = np.round(wastage.reshape(-1), 2)
grid["supplier_id"]         = np.tile(foods.set_index("food_id").loc[items_sorted, "supplier_id"].values, NDAYS)
grid["purchase_cost"]       = np.round(purch.reshape(-1) * np.tile(ucost, NDAYS), 2)

# ---------------------------------------------------------------------
# 10. SAMPLE EXACTLY 40,000 ROWS
# ---------------------------------------------------------------------
w = 0.70 + 0.30 * (grid["food_popularity_score"].values / 10.0)
p = w / w.sum()
idx = rng.choice(len(grid), size=N_ROWS, replace=False, p=p)

COLS = ["record_id","date","day","day_of_week","week_number","month","year","semester",
        "is_weekend","is_working_day","is_holiday","holiday_name","day_type",
        "event_type","event_name","is_cultural_event","is_technical_event","is_sports_event",
        "is_exam_day","is_placement_day","expected_student_attendance","actual_student_attendance",
        "staff_attendance","total_campus_attendance",
        "food_id","food_name","food_category","cuisine","meal_slot","selling_price",
        "preparation_cost","preparation_time_minutes","shelf_life_hours","food_popularity_score",
        "units_prepared","true_demand","units_sold","leftover_quantity","stockout_flag",
        "customer_count","discount_percentage","revenue","total_preparation_cost",
        "estimated_waste_cost","profit",
        "ingredient_count","opening_stock","purchased_quantity","consumed_quantity",
        "closing_stock","minimum_stock_level","inventory_wastage","supplier_id","purchase_cost",
        "temperature","humidity","rainfall","weather_condition","season",
        "previous_day_demand","previous_7_day_average_demand","previous_30_day_average_demand",
        "previous_week_demand","previous_month_demand"]

df = grid.iloc[idx][[c for c in COLS if c != "record_id"]].copy()
df = df.sort_values(["date", "meal_slot", "food_id"]).reset_index(drop=True)
df.insert(0, "record_id", [f"R{i:06d}" for i in range(1, len(df) + 1)])
df["date"] = df["date"].dt.strftime("%Y-%m-%d")
df = df[COLS]

df.to_csv("smart_canteen_dataset.csv", index=False)
print("Saved smart_canteen_dataset.csv ->", df.shape)

# ---------------------------------------------------------------------
# 11. VALIDATION REPORT
# ---------------------------------------------------------------------
print("\n" + "=" * 70)
print("VALIDATION REPORT")
print("=" * 70)
print(f"Rows                         : {len(df)}")
print(f"Columns                      : {df.shape[1]}")
print(f"Unique record_id             : {df['record_id'].nunique()}")
print(f"Duplicate (date,food_id)     : {df.duplicated(['date','food_id']).sum()}")
print(f"Unique food items            : {df['food_id'].nunique()}")
print(f"Date range                   : {df['date'].min()} -> {df['date'].max()}")
print(f"Missing values (essential)   : {df[COLS].isna().sum().sum()}")
print(f"Negative prices/costs/qty    : "
      f"{(df[['selling_price','preparation_cost','revenue','total_preparation_cost','profit','units_sold','units_prepared']] < 0).sum().sum()}")
print(f"units_sold <= units_prepared : {(df['units_sold'] <= df['units_prepared']).all()}")
print(f"leftover == prepared - sold  : {(df['leftover_quantity'] == df['units_prepared'] - df['units_sold']).all()}")
print(f"stockout matches definition  : {(df['stockout_flag'] == (df['true_demand'] > df['units_prepared']).astype(int)).all()}")
print(f"Stockout rate                : {df['stockout_flag'].mean():.2%}")
print(f"Average leftover rate        : {(df['leftover_quantity'].sum()/df['units_prepared'].sum()):.2%}")
print(f"true_demand  min / mean / max: {df['true_demand'].min()} / {df['true_demand'].mean():.1f} / {df['true_demand'].max()}")
print(f"Profit min / mean / max      : {df['profit'].min():.1f} / {df['profit'].mean():.1f} / {df['profit'].max():.1f}")
print(f"Day types                    : {df['day_type'].value_counts().to_dict()}")
print(f"Meal slots                   : {df['meal_slot'].value_counts().to_dict()}")
print(f"Seasons                      : {df['season'].value_counts().to_dict()}")
print("=" * 70)