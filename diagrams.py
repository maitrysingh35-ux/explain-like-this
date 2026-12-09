# diagrams.py
import matplotlib.pyplot as plt
import textwrap
from matplotlib.patches import FancyBboxPatch, Circle


def draw_step_diagram(topic, steps):
    """
    Draw a Canva-style infographic learning map:
    a 2x3 grid of colorful cards (max 6 points), each with
    a numbered badge, connected in a snaking reading order,
    under a bold header banner with the topic name.
    """
    if not steps:
        return None

    steps = steps[:6]
    n = len(steps)

    palette = ["#FF6B6B", "#FFA62B", "#06D6A0", "#118AB2", "#8338EC", "#EF476F"]

    cols = 2
    card_w, card_h = 5.2, 2.0
    gap_x, gap_y = 0.6, 0.55
    rows = (n + cols - 1) // cols

    header_h = 0.8
    header_gap = 0.4
    top_margin = 0.4
    bottom_margin = 0.3
    total_height = top_margin + header_h + header_gap + rows * card_h + (rows - 1) * gap_y + bottom_margin
    total_width = 12

    fig, ax = plt.subplots(figsize=(10, 10 * total_height / total_width))
    ax.axis("off")
    ax.set_xlim(0, total_width)
    ax.set_ylim(0, total_height)
    ax.set_aspect("equal")

    header_y = total_height - top_margin - header_h
    header = FancyBboxPatch(
        (0.3, header_y), 11.4, header_h,
        boxstyle="round,pad=0.02,rounding_size=0.15",
        linewidth=0, facecolor="#2B2D42", zorder=2,
    )
    ax.add_patch(header)
    title_text = textwrap.shorten(f"How {topic} Works", width=48, placeholder="...")
    ax.text(6, header_y + header_h / 2, title_text, ha="center", va="center", fontsize=17,
            fontweight="bold", color="white", zorder=3)

    start_x = 0.5
    start_y = header_y - header_gap

    positions = []
    for r in range(rows):
        for c in range(cols):
            idx = r * cols + c
            if idx >= n:
                continue
            x = start_x + c * (card_w + gap_x)
            y = start_y - r * (card_h + gap_y) - card_h
            positions.append((x, y))

    for i in range(n - 1):
        x1, y1 = positions[i]
        x2, y2 = positions[i + 1]
        color = palette[i % len(palette)]
        same_row = (i % cols) != (cols - 1) and (i + 1) < n and (i // cols) == ((i + 1) // cols)
        if same_row:
            cx1, cy1 = x1 + card_w, y1 + card_h / 2
            cx2, cy2 = x2, y2 + card_h / 2
            ax.annotate(
                "", xy=(cx2, cy2), xytext=(cx1, cy1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4,
                                 connectionstyle="arc3,rad=0.0", mutation_scale=18),
            )
        else:
            cx1, cy1 = x1 + card_w / 2, y1
            cx2, cy2 = x2 + card_w / 2, y2 + card_h
            mid_y = cy1 - gap_y / 2
            ax.plot([cx1, cx1], [cy1, mid_y], color=color, lw=2.4, zorder=1, solid_capstyle="round")
            ax.plot([cx1, cx2], [mid_y, mid_y], color=color, lw=2.4, zorder=1, solid_capstyle="round")
            ax.annotate(
                "", xy=(cx2, cy2), xytext=(cx2, mid_y),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=2.4, mutation_scale=18),
            )

    for i, ((x, y), step) in enumerate(zip(positions, steps)):
        color = palette[i % len(palette)]

        shadow = FancyBboxPatch(
            (x + 0.06, y - 0.06), card_w, card_h,
            boxstyle="round,pad=0.02,rounding_size=0.18",
            linewidth=0, facecolor="#000000", alpha=0.08, zorder=2,
        )
        ax.add_patch(shadow)

        card = FancyBboxPatch(
            (x, y), card_w, card_h,
            boxstyle="round,pad=0.02,rounding_size=0.18",
            linewidth=0, facecolor="white", zorder=3,
        )
        ax.add_patch(card)

        accent = FancyBboxPatch(
            (x, y + card_h - 0.14), card_w, 0.14,
            boxstyle="round,pad=0.0,rounding_size=0.05",
            linewidth=0, facecolor=color, zorder=4,
        )
        ax.add_patch(accent)

        badge = Circle(
            (x + 0.45, y + card_h - 0.55), 0.32,
            facecolor=color, edgecolor="white", linewidth=2, zorder=6,
        )
        ax.add_patch(badge)
        ax.text(x + 0.45, y + card_h - 0.55, str(i + 1), ha="center", va="center",
                fontsize=13, fontweight="bold", color="white", zorder=7)

        wrapped = "\n".join(textwrap.wrap(step, width=34))
        ax.text(x + card_w / 2 + 0.2, y + card_h / 2 - 0.15, wrapped,
                ha="center", va="center", fontsize=10, color="#2B2D42", zorder=5)

    fig.patch.set_facecolor("white")
    fig.tight_layout()
    return fig
