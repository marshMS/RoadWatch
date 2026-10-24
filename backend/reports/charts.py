"""SVG geometry for the dashboard charts, computed server-side so no chart library is needed."""

import math

BAR_MAX_WIDTH = 24
BAR_RADIUS = 4
BAR_GAP = 2


def _fmt(value):
    return f"{value:.1f}".rstrip("0").rstrip(".")


def sparkline(values, width=120, height=36, pad=3):
    top = max(values) or 1
    step = (width - 2 * pad) / (len(values) - 1)
    points = [(pad + i * step, height - pad - value / top * (height - 2 * pad)) for i, value in enumerate(values)]
    line = "M" + " L".join(f"{_fmt(x)},{_fmt(y)}" for x, y in points)
    area = f"{line} L{_fmt(points[-1][0])},{height} L{_fmt(points[0][0])},{height} Z"
    return {"width": width, "height": height, "line": line, "area": area, "end": points[-1]}


def nice_ticks(maximum, intervals=4):
    """Round axis ticks from 0 that cover `maximum`."""
    if maximum <= 0:
        return [0, 1]
    raw = maximum / intervals
    magnitude = 10 ** math.floor(math.log10(raw))
    step = next(m * magnitude for m in (1, 2, 5, 10) if m * magnitude >= raw)
    count = math.ceil(maximum / step)
    return [round(i * step) for i in range(count + 1)]


def _column_path(x, top, width, baseline):
    # Rounded data-end, square at the baseline
    r = min(BAR_RADIUS, width / 2, baseline - top)
    return (
        f"M{_fmt(x)},{_fmt(baseline)} V{_fmt(top + r)} "
        f"Q{_fmt(x)},{_fmt(top)} {_fmt(x + r)},{_fmt(top)} H{_fmt(x + width - r)} "
        f"Q{_fmt(x + width)},{_fmt(top)} {_fmt(x + width)},{_fmt(top + r)} V{_fmt(baseline)} Z"
    )


def column_chart(series, width=640, height=220, left=32, bottom=24, top=8):
    """Grouped columns: `series` is a list of equal-length value lists."""
    ticks = nice_ticks(max(max(values) for values in series))
    baseline = height - bottom
    plot_height = baseline - top
    group_width = (width - left) / len(series[0])
    bar_width = min(BAR_MAX_WIDTH, (group_width * 0.6 - BAR_GAP * (len(series) - 1)) / len(series))
    cluster = bar_width * len(series) + BAR_GAP * (len(series) - 1)

    def y_of(value):
        return baseline - value / ticks[-1] * plot_height

    groups = []
    for i in range(len(series[0])):
        center = left + group_width * (i + 0.5)
        start = center - cluster / 2
        bars = [
            {
                "series": s,
                "value": values[i],
                "width": bar_width,
                "path": _column_path(start + s * (bar_width + BAR_GAP), y_of(values[i]), bar_width, baseline),
            }
            for s, values in enumerate(series)
            if values[i]
        ]
        groups.append({"center": center, "bars": bars})

    return {
        "width": width,
        "height": height,
        "left": left,
        "baseline": baseline,
        "ticks": [{"value": value, "y": y_of(value)} for value in ticks],
        "groups": groups,
    }


def mini_columns(values, width=120, height=36, bar_width=4):
    """Tiny columns for a stat tile; returns one path per non-zero day."""
    top = max(values) or 1
    step = width / len(values)
    return [
        _column_path(step * i + (step - bar_width) / 2, height - value / top * height, bar_width, height)
        for i, value in enumerate(values)
        if value
    ]


def donut(counts, radius=60, gap=BAR_GAP):
    """Part-to-whole ring drawn with stroke dashes, one segment per non-zero count."""
    circumference = 2 * math.pi * radius
    total = sum(counts)
    drawn = [(i, count) for i, count in enumerate(counts) if count]
    gap = gap if len(drawn) > 1 else 0

    segments, start = [], 0
    for index, count in drawn:
        length = circumference * count / total
        dash = max(length - gap, 0)
        segments.append({
            "index": index,
            "dasharray": f"{dash:.2f} {circumference - dash:.2f}",
            "dashoffset": f"{-start:.2f}",
        })
        start += length
    return {"radius": radius, "segments": segments}


def ring(percent, radius=30):
    """A single-value meter; no fill when the rate is unknown."""
    if percent is None:
        return {"radius": radius, "dasharray": None}
    circumference = 2 * math.pi * radius
    return {"radius": radius, "dasharray": f"{circumference * percent / 100:.2f} {circumference:.2f}"}
