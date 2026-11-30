"""Render the report's coverage gap chart from outputs/coverage.csv."""

from PIL import Image, ImageDraw, ImageFont

from lab_io import OUTPUTS, read_csv


LABELS = {
    "ngay_nang": "Ngày · Nắng", "ngay_ram": "Ngày · Âm u",
    "ngay_mua": "Ngày · Mưa", "ngay_suong": "Ngày · Sương",
    "dem_nang": "Đêm · Quang", "dem_ram": "Đêm · Âm u",
    "dem_mua": "Đêm · Mưa", "dem_suong": "Đêm · Sương",
}


def font(size, bold=False):
    families = ("segoeuib.ttf", "DejaVuSans-Bold.ttf") if bold else ("segoeui.ttf", "DejaVuSans.ttf")
    for family in families:
        try:
            return ImageFont.truetype(family, size)
        except OSError:
            continue
    return ImageFont.load_default(size=size)


def main():
    rows = [row for row in read_csv(OUTPUTS / "coverage.csv") if row["scope"] == "quota"]
    if not rows or any(row["gap"] == "" for row in rows):
        raise ValueError("The chart requires a calculated gap for every quota cell")

    before = [int(row["gap_before"]) for row in rows]
    after = [int(row["gap"]) for row in rows]
    peak = max(1, *before, *after)
    step = (peak + 5) // 6
    axis_max = ((peak + step - 1) // step) * step

    width, row_height, top = 1100, 55, 183
    bottom = top + len(rows) * row_height
    canvas = Image.new("RGB", (width, bottom + 109), "#ffffff")
    draw = ImageDraw.Draw(canvas)
    title, label, body, strong = font(39, True), font(21), font(18), font(21, True)
    ink, muted, rule, slate, teal = "#15292f", "#475b64", "#d9e5e8", "#617b88", "#00766b"
    start, plot_width = 278, 705

    draw.text((40, 29), "Lỗ hổng độ phủ theo điều kiện", font=title, fill=ink)
    draw.text((42, 84), f"Tổng gap theo ô là {sum(before)} trước gộp và {sum(after)} sau gộp.",
              font=label, fill=muted)

    for x, color, legend in ((42, slate, "Gap theo ảnh"), (252, teal, "Gap sau gộp")):
        draw.rounded_rectangle((x, 134, x + 27, 147), radius=4, fill=color)
        draw.text((x + 37, 129), legend, font=body, fill=ink)

    for index, row in enumerate(rows):
        if row["basis"] == "estimate":
            y = top + index * row_height
            draw.rounded_rectangle((24, y, width - 24, y + row_height - 3), radius=7, fill="#edf8f5")

    for tick in range(0, axis_max + 1, step):
        x = start + round(plot_width * tick / axis_max)
        draw.line((x, top, x, bottom), fill=rule, width=1)
        draw.text((x, bottom + 11), str(tick), anchor="mt", font=body, fill=muted)

    for index, (row, first, second) in enumerate(zip(rows, before, after)):
        y = top + index * row_height
        cell = LABELS.get(row["cell_id"], row["cell_id"])
        estimate = row["basis"] == "estimate"
        draw.text((42, y + 12), cell + (" *" if estimate else ""),
                  font=strong if estimate else label, fill=ink)
        for value, offset, color in ((first, 8, slate), (second, 30, teal)):
            end = start + round(plot_width * value / axis_max)
            if value:
                draw.rounded_rectangle((start, y + offset, end, y + offset + 13), radius=4, fill=color)
            draw.text((end + 10, y + offset + 6), str(value), anchor="lm", font=body, fill=color)

    draw.text((start + plot_width // 2, bottom + 35), "Số lượt cảnh thiếu theo ô",
              anchor="mt", font=body, fill=muted)
    if any(row["basis"] == "estimate" for row in rows):
        draw.text((42, bottom + 75), "* Gap sau gộp của ô này dựa trên cụm ước lượng.",
                  font=body, fill=muted)
    path = OUTPUTS / "coverage_gap.png"
    canvas.save(path)
    print(f"Saved {path.name}.")


if __name__ == "__main__":
    main()
