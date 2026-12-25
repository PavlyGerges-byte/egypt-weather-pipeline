import csv, re, sys

COLS = ["city","weather_date","temp_max","temp_min","temp_mean","temp_range","precipitation_sum","wind_speed_max","heat_category"]
CITIES = {"alexandria","aswan","cairo","hurghada","luxor","mansoura","sharm","tanta"}
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")

def main(path="data/published/fct_weather_daily.csv"):
    errs, seen = [], set()
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        if r.fieldnames != COLS:
            print(f"FAIL: expected columns {COLS}, got {r.fieldnames}")
            return 1
        for i, row in enumerate(r, 2):
            c, d = (row.get("city") or "").strip(), (row.get("weather_date") or "").strip()
            if c not in CITIES: errs.append(f"Row {i}: bad city '{c}' -> use one of {sorted(CITIES)}")
            if not DATE_RE.match(d): errs.append(f"Row {i}: bad date '{d}' -> use YYYY-MM-DD")
            if (c, d) in seen: errs.append(f"Row {i}: duplicate ({c}, {d})")
            seen.add((c, d))
            try:
                tmax, tmin, tmean = float(row["temp_max"]), float(row["temp_min"]), float(row["temp_mean"])
                p, w = float(row["precipitation_sum"]), float(row["wind_speed_max"])
            except Exception as e:
                errs.append(f"Row {i}: non-numeric value ({e}) -> use decimals like 21.5"); continue
            if not (-20 <= tmin <= tmean <= tmax <= 60):
                errs.append(f"Row {i}: bad temps -> need -20 <= temp_min <= temp_mean <= temp_max <= 60")
            if p < 0 or w < 0:
                errs.append(f"Row {i}: negative rain/wind -> need >= 0")
            if not (row.get("heat_category") or "").strip():
                errs.append(f"Row {i}: empty heat_category -> e.g. mild, cool, hot")
    if errs:
        print("VALIDATION FAILED:\n" + "\n".join(f" - {e}" for e in errs[:20]))
        return 1
    print(f"VALIDATION PASSED: {len(seen)} clean rows.")
    return 0

if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "data/published/fct_weather_daily.csv"))
