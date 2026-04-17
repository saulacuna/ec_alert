"""
Test: Compare old (avg+stddev) vs new (SMA+MAD) bounds for PaywallViewsDynamicTotalDetector.

Runs both queries against reporting_sre and prints side-by-side comparison.
"""
import os
import sys

# Set config path before importing db_connectors
os.environ.setdefault("ECPY_CRED_PATH", "./ec_alert/config/config.yml")
sys.path.insert(0, os.path.dirname(__file__))

from pathlib import Path
from sqlalchemy import text
from db_connectors import mysql


def run_query(sql_file: str) -> dict:
    """Execute a query file and return first row as dict."""
    path = Path(__file__).parent / "ec_alert" / "queries" / sql_file
    query = path.read_text(encoding="utf-8")
    with mysql.start("reporting_sre").connect() as conn:
        result = conn.execute(text(query)).mappings().fetchone()
        return dict(result) if result else {}


def fmt(val, decimals=2):
    """Format a value for display."""
    if val is None:
        return "NULL"
    try:
        return f"{float(val):,.{decimals}f}"
    except (ValueError, TypeError):
        return str(val)


def main():
    print("=" * 80)
    print("PaywallViewsDynamicTotalDetector: OLD (avg+stddev) vs NEW (SMA+MAD)")
    print("=" * 80)

    print("\n[1/2] Running OLD query (avg + stddev)...")
    old = run_query("detector_paywall_views_dynamic_total.sql")

    print("[2/2] Running NEW query (SMA 14d + MAD 6m)...")
    new = run_query("detector_paywall_views_dynamic_total_sma_mad.sql")

    if not old:
        print("ERROR: Old query returned no results")
        return
    if not new:
        print("ERROR: New query returned no results")
        return

    print(f"\nHora evaluada: {old.get('days')} {old.get('hours')}:00")
    print(f"Valor actual:  {fmt(old.get('current_views'), 0)} eventos")

    print("\n" + "-" * 80)
    print(f"{'Metrica':<30} {'OLD (avg+stddev)':>20} {'NEW (SMA+MAD)':>20} {'Diff':>10}")
    print("-" * 80)

    comparisons = [
        ("Centro (avg/SMA)", "historical_avg_views", "historical_avg_views"),
        ("Dispersion (std/MAD*1.48)", "stddev_views", "stddev_views"),
        ("N observaciones", "n_obs", "n_obs"),
        ("Lower bound", "lower_bound", "lower_bound"),
        ("Upper bound", "upper_bound", "upper_bound"),
        ("Current views", "current_views", "current_views"),
        ("Z-score", "zscore", "zscore"),
        ("Moving ratio", "moving_ratio", "moving_ratio"),
    ]

    for label, old_key, new_key in comparisons:
        old_val = old.get(old_key)
        new_val = new.get(new_key)

        old_f = fmt(old_val)
        new_f = fmt(new_val)

        try:
            diff = float(new_val) - float(old_val)
            diff_f = f"{diff:+,.2f}"
        except (TypeError, ValueError):
            diff_f = "—"

        print(f"{label:<30} {old_f:>20} {new_f:>20} {diff_f:>10}")

    # Trigger analysis
    threshold = 1.28
    old_current = float(old.get("current_views", 0))
    old_avg = float(old.get("historical_avg_views", 0))
    old_std = float(old.get("stddev_views", 0))
    old_lower = max(old_avg - threshold * old_std, 0)
    old_upper = old_avg + threshold * old_std
    old_triggered = old_current < old_lower or old_current > old_upper

    new_current = float(new.get("current_views", 0))
    new_avg = float(new.get("historical_avg_views", 0))
    new_std = float(new.get("stddev_views", 0))
    new_lower = max(new_avg - threshold * new_std, 0)
    new_upper = new_avg + threshold * new_std
    new_triggered = new_current < new_lower or new_current > new_upper

    print("\n" + "-" * 80)
    print("TRIGGER ANALYSIS (threshold factor = 1.28)")
    print("-" * 80)
    print(f"{'':30} {'OLD':>20} {'NEW':>20}")
    print(f"{'Rango alerta':<30} {f'{old_lower:.0f} - {old_upper:.0f}':>20} {f'{new_lower:.0f} - {new_upper:.0f}':>20}")
    print(f"{'Valor actual':<30} {old_current:>20.0f} {new_current:>20.0f}")
    print(f"{'% de media':<30} {(old_current/old_avg*100):>19.1f}% {(new_current/new_avg*100):>19.1f}%")
    print(f"{'TRIGGERED':<30} {'SI' if old_triggered else 'NO':>20} {'SI' if new_triggered else 'NO':>20}")

    print("\n" + "=" * 80)
    print("CONCLUSION:")
    if old_triggered and not new_triggered:
        print("  SMA+MAD EVITA el falso positivo. El valor esta dentro del rango ajustado.")
    elif not old_triggered and new_triggered:
        print("  SMA+MAD DETECTA una anomalia que el metodo antiguo no veia.")
    elif old_triggered and new_triggered:
        print("  Ambos detectan la anomalia. Es una alerta real.")
    else:
        print("  Ninguno alerta. Valor normal.")
    print("=" * 80)


if __name__ == "__main__":
    main()
