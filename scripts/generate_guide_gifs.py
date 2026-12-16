"""Generate looping animated GIFs for the Ponytail Visual User Guide."""

import os
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT = 800, 420

BG = "#0F172A"
CARD = "#1E293B"
BORDER = "#334155"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
BLUE = "#38BDF8"
BLUE_BG = "#0C4A6E"
GREEN = "#4ADE80"
GREEN_BG = "#14532D"
RED = "#F87171"
RED_BG = "#7F1D1D"
AMBER = "#FBBF24"
AMBER_BG = "#78350F"


def _load_font(filename: str, size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = os.path.join("/usr/share/fonts/truetype/dejavu", filename)
    if os.path.isfile(path):
        return ImageFont.truetype(path, size)
    return ImageFont.load_default()


FONT_TITLE = _load_font("DejaVuSans-Bold.ttf", 20)
FONT_SUB = _load_font("DejaVuSans.ttf", 13)
FONT_BOLD = _load_font("DejaVuSans-Bold.ttf", 14)
FONT_BODY = _load_font("DejaVuSans.ttf", 13)
FONT_SMALL = _load_font("DejaVuSans.ttf", 11)
FONT_MONO = _load_font("DejaVuSansMono.ttf", 12)
FONT_MONO_BOLD = _load_font("DejaVuSansMono-Bold.ttf", 12)


def _new_canvas(title: str, subtitle: str) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([14, 14, WIDTH - 14, HEIGHT - 14], radius=14, fill=BG, outline=BORDER, width=2)
    draw.text((32, 28), title, font=FONT_TITLE, fill=TEXT)
    draw.text((32, 54), subtitle, font=FONT_SUB, fill=MUTED)
    draw.line([(32, 78), (WIDTH - 32, 78)], fill=BORDER, width=1)
    return img, draw


def _save_gif(frames: list[Image.Image], path: str, durations: list[int]) -> None:
    pal_frames = [f.convert("P", palette=Image.ADAPTIVE, colors=128) for f in frames]
    pal_frames[0].save(
        path,
        save_all=True,
        append_images=pal_frames[1:],
        duration=durations,
        loop=0,
        optimize=True,
    )


def build_ladder_walkthrough_gif(path: str) -> None:
    """Animate a real request climbing the 6-rung Ladder of Laziness."""
    rungs = [
        ("1. YAGNI", "Does this feature need to exist?", "User asked for delete confirmation -> Yes, needed."),
        ("2. Codebase", "Is a modal already in the repo?", "Checked src/components/ -> None found."),
        ("3. Stdlib / Native", "Does the browser have it built in?", "MATCH! HTML5 <dialog> + showModal() (0 deps, 8 lines)."),
        ("4. Installed Dep", "Use an already-installed package?", "SKIPPED (Rung 3 already solved it)."),
        ("5. One-Liner", "Can it be one glance-readable line?", "SKIPPED (Rung 3 already solved it)."),
        ("6. Min Code + Test", "Write minimum code + small test", "SKIPPED (Rung 3 already solved it)."),
    ]

    # States per frame: (active_idx, resolved_at_3, skip_reveal_count, dur_ms)
    steps = [
        (-1, False, 0, 700),
        (0, False, 0, 800),
        (1, False, 0, 800),
        (2, False, 0, 750),
        (2, True, 0, 800),
        (2, True, 1, 600),
        (2, True, 2, 600),
        (2, True, 3, 1800),
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []

    for active_idx, resolved, skip_reveal, dur in steps:
        img, draw = _new_canvas(
            "How Ponytail Thinks: The 6-Rung Ladder",
            'Task: "Add a delete confirmation modal"  —  Stops at the first rung that works',
        )

        y = 94
        for idx, (label, question, note) in enumerate(rungs):
            fill = CARD
            outline = BORDER
            badge_bg = BORDER
            badge_fg = MUTED
            status = "WAIT"

            if resolved and idx > 2 and (idx - 2) <= skip_reveal:
                fill = "#131C2E"
                outline = "#243044"
                status = "SKIP"
                badge_bg = "#243044"
                badge_fg = "#64748B"
            elif idx < active_idx or (resolved and idx < 2):
                fill = CARD
                outline = BLUE
                badge_bg = BLUE_BG
                badge_fg = BLUE
                status = "PASS"
            elif idx == active_idx and resolved and idx == 2:
                fill = "#112920"
                outline = GREEN
                badge_bg = GREEN_BG
                badge_fg = GREEN
                status = "STOP!"
            elif idx == active_idx:
                fill = "#132A42"
                outline = AMBER
                badge_bg = AMBER_BG
                badge_fg = AMBER
                status = "CHECK"

            draw.rounded_rectangle([32, y, WIDTH - 32, y + 44], radius=8, fill=fill, outline=outline, width=2)
            draw.rounded_rectangle([42, y + 10, 102, y + 34], radius=5, fill=badge_bg)
            draw.text((52, y + 15), status, font=FONT_MONO_BOLD, fill=badge_fg)

            is_skipped = resolved and idx > 2 and (idx - 2) <= skip_reveal
            title_color = "#64748B" if is_skipped else TEXT
            note_color = GREEN if (resolved and idx == 2) else ("#475569" if is_skipped else MUTED)
            draw.text((116, y + 7), f"{label}  —  {question}", font=FONT_BOLD, fill=title_color)
            draw.text((116, y + 25), note, font=FONT_SMALL, fill=note_color)
            y += 51

        frames.append(img)
        durations.append(dur)

    _save_gif(frames, path, durations)


def build_before_after_diff_gif(path: str) -> None:
    """Animate side-by-side Standard Agent vs Ponytail code diffs."""
    cases = [
        {
            "subtitle": "Case 1: Delete Confirmation Modal  (Frontend UI)",
            "bad_title": "Standard Agent: 35 Lines + 1 New Dep",
            "bad_lines": [
                "$ npm install @radix-ui/react-dialog",
                "import * as Dialog from '@radix-ui/react-dialog';",
                "<Dialog.Root>",
                "  <Dialog.Trigger asChild>...</Dialog.Trigger>",
                "  <Dialog.Portal><Dialog.Overlay />",
                "    <Dialog.Content>...</Dialog.Content>",
                "  </Dialog.Portal>",
                "</Dialog.Root>",
            ],
            "bad_pct": 0.92,
            "bad_stat": "35 LOC + external package",
            "good_title": "Ponytail: 8 Lines + 0 Deps (-77%)",
            "good_lines": [
                "<!-- Browser native <dialog> -->",
                '<dialog id="confirm-del">',
                "  <p>Delete this item?</p>",
                '  <button onclick="del.close()">Cancel</button>',
                '  <button onclick="doDelete()">Delete</button>',
                "</dialog>",
                "<!-- Open: del.showModal() -->",
            ],
            "good_pct": 0.22,
            "good_stat": "8 LOC, native focus trap & Esc",
        },
        {
            "subtitle": "Case 2: FastAPI Rate Limiting  (Backend API)",
            "bad_title": "Standard Agent: 128 Lines Speculative",
            "bad_lines": [
                "$ pip install slowapi limits redis",
                "# Generates 5 competing options:",
                "class SlidingWindowRateLimiter: ...",
                "redis_client = Redis.from_url(...)",
                "app.add_middleware(CustomLimiter)",
                "@app.exception_handler(RateLimitExceeded)",
                "# + custom token buckets & multi-tier config",
            ],
            "bad_pct": 0.98,
            "bad_stat": "128 LOC, 3 speculative layers",
            "good_title": "Ponytail: 10 Lines + Debt Tag (-92%)",
            "good_lines": [
                "from slowapi import Limiter",
                "limiter = Limiter(key_func=get_remote_address)",
                "app.state.limiter = limiter",
                '@app.get("/api/data")',
                '@limiter.limit("10/minute")',
                "async def get_data(request: Request):",
                "  # shortcut: in-memory; Redis if multi-worker",
            ],
            "good_pct": 0.12,
            "good_stat": "10 LOC + explicit upgrade trigger",
        },
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []

    for case in cases:
        # 7 frames per case: progressively reveal lines and bar fill
        for step in range(1, 8):
            img, draw = _new_canvas("Before vs. After: Real Code Diffs", case["subtitle"])

            # Left panel (Standard Agent)
            draw.rounded_rectangle([28, 92, 392, 394], radius=10, fill="#1F1620", outline=RED, width=2)
            draw.rounded_rectangle([28, 92, 392, 126], radius=10, fill=RED_BG)
            draw.text((40, 101), case["bad_title"], font=FONT_BOLD, fill=TEXT)

            max_bad = min(len(case["bad_lines"]), step + 2)
            ly = 138
            for line in case["bad_lines"][:max_bad]:
                draw.text((40, ly), line[:44], font=FONT_MONO, fill="#FCA5A5")
                ly += 22

            # Progress bar left
            draw.rounded_rectangle([40, 344, 380, 362], radius=4, fill="#2A1B24", outline=BORDER)
            fill_w = int(336 * case["bad_pct"] * min(1.0, step / 4.0))
            if fill_w > 4:
                draw.rounded_rectangle([42, 346, 42 + fill_w, 360], radius=3, fill=RED)
            draw.text((40, 369), case["bad_stat"], font=FONT_SMALL, fill=RED)

            # Right panel (Ponytail)
            draw.rounded_rectangle([408, 92, 772, 394], radius=10, fill="#11241E", outline=GREEN, width=2)
            draw.rounded_rectangle([408, 92, 772, 126], radius=10, fill=GREEN_BG)
            draw.text((420, 101), case["good_title"], font=FONT_BOLD, fill=TEXT)

            max_good = min(len(case["good_lines"]), step + 2)
            ly = 138
            for line in case["good_lines"][:max_good]:
                draw.text((420, ly), line[:44], font=FONT_MONO, fill="#86EFAC")
                ly += 22

            # Progress bar right
            draw.rounded_rectangle([420, 344, 760, 362], radius=4, fill="#162E25", outline=BORDER)
            fill_w_g = int(336 * case["good_pct"] * min(1.0, step / 4.0))
            if fill_w_g > 4:
                draw.rounded_rectangle([422, 346, 422 + fill_w_g, 360], radius=3, fill=GREEN)
            draw.text((420, 369), case["good_stat"], font=FONT_SMALL, fill=GREEN)

            frames.append(img)
            durations.append(1200 if step == 7 else 450)

    _save_gif(frames, path, durations)


def build_antigravity_workflow_gif(path: str) -> None:
    """Animate how Ponytail works on-demand inside Antigravity."""
    coding_nodes = [
        ("1. Coding Task", "Feature / Bugfix"),
        ("2. /ponytail", "Write lean + test"),
        ("3. Review", "/ponytail-review"),
        ("4. Debt", "/ponytail-debt"),
        ("5. Task-to-PR", "Clean PR ready"),
    ]

    frames: list[Image.Image] = []
    durations: list[int] = []

    for step in range(0, 12):
        img, draw = _new_canvas(
            "Antigravity On-Demand Workflow",
            "Global plugin skills activate ONLY when you invoke them on coding tasks",
        )

        # Top Track: Coding Task
        draw.text((32, 92), "CODING WORKSPACE (Invoke Ponytail On-Demand)", font=FONT_BOLD, fill=BLUE)
        active_node = step % 6  # 0..4 highlights node, 5 holds complete

        x = 32
        node_w = 136
        gap = 14
        for idx, (title, sub) in enumerate(coding_nodes):
            is_active = idx == active_node or active_node == 5
            is_done = idx < active_node
            fill = "#112920" if (is_done or active_node == 5) else ("#132A42" if is_active else CARD)
            outline = GREEN if (is_done or active_node == 5) else (BLUE if is_active else BORDER)

            draw.rounded_rectangle([x, 120, x + node_w, 212], radius=8, fill=fill, outline=outline, width=2)
            draw.text((x + 10, 136), title, font=FONT_BOLD, fill=TEXT)
            draw.text((x + 10, 162), sub, font=FONT_SMALL, fill=GREEN if (is_done or active_node == 5) else MUTED)

            if idx < len(coding_nodes) - 1:
                ax = x + node_w + 2
                draw.text((ax, 156), "->", font=FONT_BOLD, fill=GREEN if is_done else MUTED)
            x += node_w + gap

        # Divider
        draw.line([(32, 240), (WIDTH - 32, 240)], fill=BORDER, width=1)

        # Bottom Track: Non-Coding Task
        draw.text((32, 256), "NON-CODING WORKSPACE (Docs, Reports, Research)", font=FONT_BOLD, fill=AMBER)
        draw.rounded_rectangle([32, 284, 340, 368], radius=8, fill=CARD, outline=AMBER, width=2)
        draw.text((46, 300), "Task: Write report or plan", font=FONT_BOLD, fill=TEXT)
        draw.text((46, 326), "No /ponytail slash command invoked", font=FONT_SMALL, fill=MUTED)

        draw.text((356, 316), "->", font=FONT_BOLD, fill=AMBER)

        draw.rounded_rectangle([390, 284, WIDTH - 32, 368], radius=8, fill="#1C1917", outline=GREEN, width=2)
        draw.text((406, 300), "Ponytail Stays Dormant (Zero Interference)", font=FONT_BOLD, fill=GREEN)
        draw.text((406, 326), "Full prose, rich formatting & other skills work normally.", font=FONT_SMALL, fill=TEXT)

        draw.text((32, 384), "Tip: Use /ponytail-audit quarterly to scan a whole repo for dead code & bugs.", font=FONT_SMALL, fill=MUTED)

        frames.append(img)
        durations.append(1100 if active_node == 5 else 600)

    _save_gif(frames, path, durations)


def generate_all_gifs(output_dir: str = "docs/assets/guide") -> list[str]:
    """Render all 3 visual user guide GIFs into output_dir and return their paths."""
    os.makedirs(output_dir, exist_ok=True)
    paths = [
        os.path.join(output_dir, "ladder-walkthrough.gif"),
        os.path.join(output_dir, "before-after-diff.gif"),
        os.path.join(output_dir, "antigravity-workflow.gif"),
    ]
    build_ladder_walkthrough_gif(paths[0])
    build_before_after_diff_gif(paths[1])
    build_antigravity_workflow_gif(paths[2])
    return paths


if __name__ == "__main__":
    created = generate_all_gifs()
    for p in created:
        print(f"Generated {p} ({os.path.getsize(p)} bytes)")
