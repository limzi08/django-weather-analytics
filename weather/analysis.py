import numpy as np
import pandas as pd
from .models import WeatherRecord


def _clean_float(val):
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return None
    return round(float(val), 2)


def analyze_weather(city_id: int | None = None) -> dict:
    qs = WeatherRecord.objects.select_related("city").order_by("date", "id")
    if city_id:
        qs = qs.filter(city_id=city_id)

    rows = list(
        qs.values(
            "date",
            "city__id",
            "city__name",
            "temp_mean",
            "temp_max",
            "temp_min",
            "precipitation",
        )
    )

    if not rows:
        return {
            "has_data": False,
            "total_records": 0,
            "summary": {
                "avg_temp_mean": None,
                "rainy_days": 0,
                "temp_rain_correlation": None,
                "hottest_day": None,
                "wettest_day": None,
            },
            "monthly_summary": [],
            "series": {
                "dates": [],
                "temp_mean": [],
                "rolling_temp_7d": [],
                "precipitation": [],
                "rolling_precip_7d": [],
            },
        }

    df = pd.DataFrame(rows)
    df["date_dt"] = pd.to_datetime(df["date"])
    df["date_str"] = df["date_dt"].dt.strftime("%Y-%m-%d")

    for col in ["temp_mean", "temp_max", "temp_min", "precipitation"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    # Jika semua kota digabung, agregasi per tanggal agar grafik harian tidak tumpang tindih
    if city_id:
        daily_df = df.sort_values("date_dt").copy()
    else:
        daily_df = (
            df.groupby("date_dt", as_index=False)
            .agg(
                date_str=("date_str", "first"),
                temp_mean=("temp_mean", "mean"),
                temp_max=("temp_max", "max"),
                temp_min=("temp_min", "min"),
                precipitation=("precipitation", "mean"),
            )
            .sort_values("date_dt")
        )

    # Rata-rata bergerak 7 hari
    daily_df["rolling_temp_7d"] = (
        daily_df["temp_mean"].rolling(window=7, min_periods=1).mean()
    )
    daily_df["rolling_precip_7d"] = (
        daily_df["precipitation"].rolling(window=7, min_periods=1).mean()
    )

    # Hari terpanas & hari terbasah (dari data mentah terfilter)
    hottest_day = None
    valid_hot = df.dropna(subset=["temp_max"])
    if not valid_hot.empty:
        hot_row = valid_hot.loc[valid_hot["temp_max"].idxmax()]
        hottest_day = {
            "date": hot_row["date_str"],
            "city": hot_row["city__name"],
            "temp_max": _clean_float(hot_row["temp_max"]),
        }

    wettest_day = None
    valid_wet = df.dropna(subset=["precipitation"])
    if not valid_wet.empty:
        wet_row = valid_wet.loc[valid_wet["precipitation"].idxmax()]
        wettest_day = {
            "date": wet_row["date_str"],
            "city": wet_row["city__name"],
            "precipitation": _clean_float(wet_row["precipitation"]),
        }

    # Jumlah hari hujan (curah hujan > 0 mm)
    rainy_days = int((df["precipitation"].fillna(0) > 0).sum())

    # Korelasi suhu rata-rata dengan curah hujan
    corr_df = df[["temp_mean", "precipitation"]].dropna()
    corr_val = None
    if len(corr_df) >= 2 and corr_df["temp_mean"].nunique() > 1 and corr_df["precipitation"].nunique() > 1:
        corr_val = _clean_float(corr_df["temp_mean"].corr(corr_df["precipitation"]))

    # Ringkasan per bulan
    df["month"] = df["date_dt"].dt.to_period("M").astype(str)
    monthly_grp = (
        df.groupby("month", as_index=False)
        .agg(
            avg_temp=("temp_mean", "mean"),
            total_precip=("precipitation", "sum"),
            rainy_days=("precipitation", lambda s: int((s.fillna(0) > 0).sum())),
        )
        .sort_values("month")
    )
    monthly_summary = [
        {
            "month": r["month"],
            "avg_temp": _clean_float(r["avg_temp"]),
            "total_precip": _clean_float(r["total_precip"]),
            "rainy_days": int(r["rainy_days"]),
        }
        for _, r in monthly_grp.iterrows()
    ]

    return {
        "has_data": True,
        "total_records": len(df),
        "summary": {
            "avg_temp_mean": _clean_float(df["temp_mean"].mean()),
            "avg_precipitation": _clean_float(df["precipitation"].mean()),
            "rainy_days": rainy_days,
            "temp_rain_correlation": corr_val,
            "hottest_day": hottest_day,
            "wettest_day": wettest_day,
        },
        "monthly_summary": monthly_summary,
        "series": {
            "dates": daily_df["date_str"].tolist(),
            "temp_mean": [_clean_float(x) for x in daily_df["temp_mean"].tolist()],
            "rolling_temp_7d": [_clean_float(x) for x in daily_df["rolling_temp_7d"].tolist()],
            "precipitation": [_clean_float(x) for x in daily_df["precipitation"].tolist()],
            "rolling_precip_7d": [_clean_float(x) for x in daily_df["rolling_precip_7d"].tolist()],
        },
    }
