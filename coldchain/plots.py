import io
import threading
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
from matplotlib.figure import Figure

_lock = threading.Lock()


def render(rows, metric):
    with _lock:
        fig = Figure(figsize=(8, 3.2), tight_layout=True)
        ax = fig.subplots()
        ordered = list(reversed(rows))
        if metric == "route":
            return _route(fig, ax, ordered)
        ax.plot([datetime.fromisoformat(r["timestamp"]) for r in ordered],
                [r[metric] for r in ordered], marker=".", linewidth=1.5)
        ax.set_ylabel({"temperature_c": "Temperature (°C)", "shock_g": "Shock (g)"}[metric])
        ax.set_xlabel("UTC timestamp")
        if ordered:
            import matplotlib.dates as dates
            locator = dates.AutoDateLocator(minticks=3, maxticks=6)
            ax.xaxis.set_major_locator(locator)
            ax.xaxis.set_major_formatter(dates.ConciseDateFormatter(locator))
            ax.tick_params(axis="x", labelrotation=20)
        ax.grid(alpha=.25)
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png")
        return buffer.getvalue()


def _route(fig, ax, ordered):
    """Simulated route: longitude on x, latitude on y; start and latest point marked."""
    lon = [r["longitude"] for r in ordered]
    lat = [r["latitude"] for r in ordered]
    ax.plot(lon, lat, linewidth=1.5)
    if ordered:
        ax.scatter(lon[0], lat[0], marker="o", s=40, label="start", zorder=3)
        ax.scatter(lon[-1], lat[-1], marker="s", s=50, label="latest", zorder=3)
        ax.legend(loc="best")
    ax.set_xlabel("Longitude (°)")
    ax.set_ylabel("Latitude (°)")
    ax.grid(alpha=.25)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png")
    return buffer.getvalue()
