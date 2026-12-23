"""Draw every picture in the project and write the small file the web page reads.

Run `python -m src.charts` from the project folder. The page gets drawings and a
handful of headline numbers, never a table of daily prices: those are AAA's.
"""
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import numpy as np
import pandas as pd
from matplotlib import font_manager

from src.data import JUMP, daily_changes, load_prices

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
SUMMARY_FILE = ROOT / "results" / "summary.json"
SOURCE = "Data: AAA daily metro average, collected by lykmapipo/US-Gas-Prices"
CHART_DAYS = 175  # about six months: long enough for several cycles, still readable
PAGE_DAYS = 120

NAVY, WHITE, BLUE, ORANGE = "#0E1F45", "#FFFFFF", "#8FA6D6", "#FF7A3C"
TEXT, GRID = "#CDD8F0", "#2A3D6B"


def set_style():
    installed = {f.name for f in font_manager.fontManager.ttflist}
    choices = ["Trebuchet MS", "Fira Sans", "DejaVu Sans"]
    plt.rcParams.update({
        "font.family": next(f for f in choices if f in installed),
        "font.size": 13,
        "figure.facecolor": NAVY, "axes.facecolor": NAVY, "savefig.facecolor": NAVY,
        "text.color": WHITE, "axes.labelcolor": TEXT,
        "xtick.color": TEXT, "ytick.color": TEXT,
        "axes.edgecolor": GRID, "grid.color": GRID, "grid.linewidth": 1,
        "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
        "xtick.major.size": 0, "ytick.major.size": 0,
        "lines.solid_capstyle": "round", "lines.solid_joinstyle": "round",
    })


def new_chart(title, subtitle, note=SOURCE, bottom=0.17):
    """A 10 x 5.6 inch figure with a title that says what the chart shows."""
    fig, ax = plt.subplots(figsize=(10, 5.6))
    fig.subplots_adjust(left=0.08, right=0.955, top=0.77, bottom=bottom)
    texts = [fig.text(0.035, 0.925, title, fontsize=19, fontweight="bold"),
             fig.text(0.035, 0.865, subtitle, fontsize=13, color=TEXT),
             fig.text(0.035, 0.03, note, fontsize=10.5, color=BLUE)]
    for text in texts:  # fonts differ between computers, so shrink anything too wide
        wide = text.get_window_extent().width / (0.93 * fig.bbox.width)
        text.set_fontsize(text.get_fontsize() / max(1, wide))
    ax.set_axisbelow(True)
    return fig, ax


def save(fig, name):
    ASSETS.mkdir(exist_ok=True)
    fig.savefig(ASSETS / name, dpi=160)
    plt.close(fig)
    print(f"wrote assets/{name}")


def nice_date(day):
    return f"{day:%b} {day.day}, {day.year}"


def recent(prices, days):
    return prices[prices.index > prices.index[-1] - pd.Timedelta(days=days)]


def unbroken_runs(prices):
    """Split the prices wherever a day is missing, so no line crosses a gap."""
    gap = prices.index.to_series().diff() > pd.Timedelta(days=1)
    return [run for _, run in prices.groupby(gap.cumsum())]


def jump_days(prices):
    changes = daily_changes(prices)
    return changes[changes >= JUMP]


# --- The two charts that only need the price data ---

def price_cycle(prices):
    shown = recent(prices, CHART_DAYS)
    jumps = jump_days(shown)
    fig, ax = new_chart(
        "Columbus gas prices jump fast, then slip back slowly",
        f"Regular, {nice_date(shown.index[0])} to {nice_date(shown.index[-1])}. "
        "Orange marks a one-day jump of 5+ cents; breaks are missing days.",
    )
    for run in unbroken_runs(shown):
        ax.plot(run.index, run, color=BLUE, lw=2.2, marker="o" if len(run) == 1 else None, ms=4)
    for day in jumps.index:
        pair = shown[day - pd.Timedelta(days=1):day]
        ax.plot(pair.index, pair, color=ORANGE, lw=4)
        ax.plot(day, shown[day], "o", color=ORANGE, ms=9, mec=NAVY, mew=1.5)

    big = jumps.idxmax()
    ax.annotate(f"up {jumps[big] * 100:.0f} cents in a day", (big, shown[big]),
                xytext=(12, 8), textcoords="offset points", fontsize=12)
    last = shown.index[-1]
    ax.annotate(f"${shown.iloc[-1]:.2f}", (last, shown.iloc[-1]), xytext=(0, 12),
                textcoords="offset points", ha="center", fontsize=12)
    ax.yaxis.set_major_formatter("${x:.2f}")
    ax.xaxis.set_major_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b"))
    ax.set_ylim(np.floor(shown.min() * 4) / 4, np.ceil(shown.max() * 4) / 4)
    ax.grid(axis="y")
    save(fig, "price-cycle.png")


def jumps_by_weekday(prices):
    changes = daily_changes(prices)
    names = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    is_jump = changes >= JUMP
    table = is_jump.groupby(is_jump.index.day_of_week).agg(["sum", "count"]).reindex(range(7))
    share = 100 * table["sum"] / table["count"]
    title = "How often a jump shows up in AAA's average, by day"
    if table["sum"][0] == 0 and table["sum"][6] == 0:
        title = "No jump of 5+ cents has shown up in AAA's average on a Sunday or Monday"

    fig, ax = new_chart(
        title,
        "Share of days with a jump of 5+ cents, by the day the jump shows up in AAA's average",
        f"{table['sum'].sum()} jumps in {table['count'].sum()} back-to-back days. AAA's average can "
        f"trail the pumps by a day, so stations may have raised prices the day before.\n{SOURCE}",
        bottom=0.24,
    )
    ax.bar(names, share, width=0.5, color=ORANGE)
    for i, value in enumerate(share):
        ax.text(i, value + 0.8, f"{value:.0f}%", ha="center", fontsize=15, fontweight="bold")
    ax.set_xticks(range(7), [f"{n}\n{a} of {b}" for n, a, b in
                             zip(names, table["sum"], table["count"])])
    ax.set_yticks([])
    ax.set_ylim(0, share.max() * 1.15)
    save(fig, "jumps-by-weekday.png")


# --- The page: a drawing of recent prices, and five numbers ---

def history_svg(prices, name, width, height, size):
    """Draw recent prices as an SVG. Points are rounded to whole pixels, so this
    is a picture of the shape and not a copy of the price table."""
    shown = recent(prices, PAGE_DAYS)
    first, last = shown.index[0], shown.index[-1]
    low, high = np.floor(shown.min() * 2) / 2, np.ceil(shown.max() * 2) / 2
    left, right, top, bottom = 0, width - 26, 14, height - 30
    axis = size * 3.2  # room for the dollar labels

    def x(day):
        return round(left + axis + (right - left - axis) * (day - first).days / (last - first).days)

    def y(price):
        return round(bottom - (bottom - top) * (price - low) / (high - low))

    def when(day):  # 0 to 1, used by style.css to draw the line from left to right
        return f"{(day - first).days / (last - first).days:.3f}"

    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
           f'font-size="{size}" fill="{TEXT}">']
    for tick in np.arange(low, high + 0.01, 0.5):
        out.append(f'<path d="M{axis:.0f} {y(tick)}H{width}" stroke="{GRID}"/>'
                   f'<text x="0" y="{y(tick) + size * 0.35:.0f}">${tick:.2f}</text>')
    for month in pd.date_range(first, last, freq="MS"):
        if (last - month).days > 10:
            out.append(f'<text x="{x(month)}" y="{height - 4}">{month:%b}</text>')

    line = 'fill="none" stroke-linecap="round" stroke-linejoin="round" pathLength="1"'
    for run in unbroken_runs(shown):
        a, b = run.index[0], run.index[-1]
        points = "L".join(f"{x(d)} {y(p)}" for d, p in run.items())
        if a == b:
            points += "h.1"
        out.append(f'<path class="line" style="--at:{when(a)};--span:{float(when(b)) - float(when(a)):.3f}" '
                   f'd="M{points}" {line} stroke="{BLUE}" stroke-width="3"/>')
    for day in jump_days(shown).index:
        before = day - pd.Timedelta(days=1)
        out.append(f'<g class="jump" style="--at:{when(day)}">'
                   f'<path d="M{x(before)} {y(shown[before])}L{x(day)} {y(shown[day])}" '
                   f'stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>'
                   f'<circle cx="{x(day)}" cy="{y(shown[day])}" r="6" fill="{ORANGE}" '
                   f'stroke="{NAVY}" stroke-width="2"/></g>')
    out.append("</svg>")
    (ASSETS / name).write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"wrote assets/{name}")


def demo_json(prices, summary):
    latest = summary["latest"]
    if latest["as_of"] != f"{prices.index[-1]:%Y-%m-%d}":
        raise SystemExit("results/summary.json is older than the prices: run python -m src.model")
    demo = {
        "as_of": latest["as_of"],
        "price": round(latest["price"], 2),
        "jump_probability": round(latest["jump_probability"], 4),
        "cutoff": round(summary["cutoff"], 4),
        "advice": latest["advice"],
    }
    (ASSETS / "demo.json").write_text(json.dumps(demo, indent=2) + "\n", encoding="utf-8")
    print("wrote assets/demo.json")


# --- The two charts that need the model's results. Titles follow the numbers. ---

def likely_range(share, n, z=1.96):
    """95% Wilson range for a share seen in n days."""
    middle = (share + z**2 / (2 * n)) / (1 + z**2 / n)
    half = z * np.sqrt(share * (1 - share) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return max(0, middle - half), middle + half


def calibration(summary):
    groups = pd.DataFrame(summary["calibration"])
    top = groups.iloc[-1]
    low, high = likely_range(top["actual"], top["n"])
    if top["predicted"] > high:
        title = "In the test, the model's strongest warnings were too strong"
    elif top["predicted"] < low:
        title = "The model's strongest warnings were not strong enough"
    else:
        title = "The model's strongest warnings were about right, given the small sample"

    fig, ax = new_chart(
        title,
        f"Where it was most sure, it said {top['predicted']:.0%} on average, "
        f"and a jump came {top['actual']:.0%} of the time",
        f"{summary['n_test_days']} test days with {summary['n_test_jumps']} jumps, split into "
        f"{len(groups)} equal groups by predicted chance. Lines show a 95% range that treats days as "
        f"independent.\n{SOURCE}",
        bottom=0.26,
    )
    ranges = [likely_range(a, n) for a, n in zip(groups["actual"], groups["n"])]
    limit = 1.08 * max(groups["predicted"].max(), max(high for _, high in ranges))
    ax.plot([0, limit], [0, limit], color=TEXT, lw=1.5, ls=(0, (5, 4)))
    ax.text(limit * 0.99, limit * 0.79, "perfect match", ha="right", fontsize=12, color=TEXT)
    for (_, row), (low, high) in zip(groups.iterrows(), ranges):
        ax.plot([row["predicted"]] * 2, [low, high], color=BLUE, lw=2.5)
        ax.plot(row["predicted"], row["actual"], "o", color=ORANGE, ms=11, mec=NAVY, mew=1.5,
                clip_on=False, zorder=3)
    ax.set_xlim(-0.01, limit)
    ax.set_ylim(-0.02, limit)
    ax.xaxis.set_major_locator(mticker.MultipleLocator(0.1))
    ax.yaxis.set_major_locator(mticker.MultipleLocator(0.1))
    ax.xaxis.set_major_formatter(mticker.PercentFormatter(1, decimals=0))
    ax.yaxis.set_major_formatter(mticker.PercentFormatter(1, decimals=0))
    ax.set_xlabel("Chance of a jump the model gave")
    ax.set_ylabel("How often a jump came")
    ax.grid(axis="y")
    save(fig, "calibration.png")


def savings(summary):
    """Uses the lagged test, where the driver pays the next day's AAA figure."""
    rows = {row["strategy"]: row for row in summary["backtest_lagged"]}
    details = summary["backtest_details"]["backtest_lagged"]
    fixed_day = details["best_weekday_before_test"]
    day = fixed_day.split()[-1]
    title = f"Gas up on {day}: {rows[fixed_day]['cents_saved_vs_empty']:.1f} cents a gallon saved in our test"
    if rows[fixed_day]["cents_saved_vs_empty"] <= 0:
        title = "What each strategy saved in our test"

    fig, ax = new_chart(
        title,
        "Cents saved per gallon, against a driver who fills up only when empty. Lines show 95% ranges.",
        f"Driver needs gas about every {summary['backtest_details']['tank_days']} days and pays AAA's next-day "
        f"figure, since the average can trail the pumps. Test starts {nice_date(pd.Timestamp(summary['test_start']))}.\n"
        f"{fixed_day.split()[-1]} was the cheapest fixed day before the test began. {SOURCE}",
        bottom=0.24,
    )
    fig.subplots_adjust(left=0.24)
    names = ["Model advice", "Weekday-rate advice", fixed_day, "Perfect hindsight"]
    labels = ["Model's advice", "Weekday rate alone", f"Fill up e{fixed_day[1:]}", "Knowing the future"]
    for i, name in enumerate(names):
        row = rows[name]
        color = ORANGE if name == fixed_day else BLUE
        ax.plot([row["low"], row["high"]], [i, i], color=color, lw=3)
        ax.plot(row["cents_saved_vs_empty"], i, "o", color=color, ms=12, mec=NAVY, mew=1.5)
        ax.text(row["cents_saved_vs_empty"], i - 0.2, f"{row['cents_saved_vs_empty']:.1f}¢",
                ha="center", fontsize=14, fontweight="bold")
    ax.axvline(0, color=TEXT, lw=2, zorder=1)
    ax.set_yticks(range(len(names)), labels, fontsize=14, color=WHITE)
    ax.set_ylim(len(names) - 0.5, -0.6)
    ax.xaxis.set_major_formatter("{x:.0f}¢")
    ax.grid(axis="x")
    save(fig, "savings.png")


def main():
    set_style()
    prices = load_prices()
    price_cycle(prices)
    jumps_by_weekday(prices)
    if not SUMMARY_FILE.exists():
        print("results/summary.json is missing, so calibration.png, savings.png and the page's "
              "files were skipped. Run python -m src.model and python -m src.backtest first.")
        return
    summary = json.loads(SUMMARY_FILE.read_text())
    calibration(summary)
    if "backtest_lagged" in summary:
        savings(summary)
    else:
        print("skipped savings.png: run python -m src.backtest first")
    demo_json(prices, summary)
    history_svg(prices, "history.svg", 1040, 260, 15)
    history_svg(prices, "history-small.svg", 335, 220, 13)


if __name__ == "__main__":
    main()
