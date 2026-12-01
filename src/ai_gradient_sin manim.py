"""Compare gradient-descent learning rates with Manim.

Run from the repository root with:
    python "src/ai_gradient_sin manim.py"
"""

import math
import shutil
import subprocess
import sys
from pathlib import Path

from manim import (
    Axes,
    BLUE,
    DashedLine,
    Dot,
    FadeIn,
    GREEN,
    GRAY_B,
    DOWN,
    Line,
    RED,
    Scene,
    Text,
    Transform,
    UP,
    WHITE,
    Write,
    YELLOW,
    Create,
    linear,
)


def gradient_descent_on_sin(
    start: float, learning_rate: float, steps: int
) -> list[tuple[float, float]]:
    """Return each (x, sin(x)) while minimizing sin(x)."""
    x = start
    history = [(x, math.sin(x))]

    for _ in range(steps):
        gradient = math.cos(x)
        x -= learning_rate * gradient
        history.append((x, math.sin(x)))

    return history


class GradientDescentRates(Scene):
    """Animate the same sin(x) descent with three learning rates."""

    def construct(self) -> None:
        title = Text("Gradient Descent on sin(x)", font_size=38)
        title.to_edge(UP, buff=0.25)
        update_rule = Text(
            r"Update: x_next = x - learning_rate * \grad(f(x))",
            font_size=22,
        ).next_to(title, DOWN, buff=0.12)
        self.play(Write(title), FadeIn(update_rule))

        rates = [0.1, 0.5, 2.0]
        colors = [YELLOW, GREEN, RED]
        labels = ["slow", "converges", "oscillates"]
        centers = [-4.65, 0.0, 4.65]
        steps = 10

        axes_list: list[Axes] = []
        dots: list[Dot] = []
        readouts: list[Text] = []
        histories = [
            gradient_descent_on_sin(0.0, rate, steps) for rate in rates
        ]

        for rate, color, label, center_x, history in zip(
            rates, colors, labels, centers, histories
        ):
            heading = Text(
                f"rate = {rate:g}: {label}",
                font_size=18,
                color=color,
            ).move_to([center_x, 1.95, 0])
            axes = Axes(
                x_range=[-2.5, 0.5, 0.5],
                y_range=[-1.2, 0.4, 0.4],
                x_length=3.45,
                y_length=2.3,
                tips=False,
                axis_config={"color": GRAY_B, "include_numbers": False},
            ).move_to([center_x, -0.45, 0])
            curve = axes.plot(
                lambda x: math.sin(x),
                x_range=[-2.5, 0.5],
                color=BLUE,
                stroke_width=3,
            )
            minimum_x = -math.pi / 2
            minimum = axes.c2p(minimum_x, -1)
            minimum_marker = Dot(minimum, color=WHITE, radius=0.055)
            minimum_line = DashedLine(
                minimum,
                axes.c2p(minimum_x, 0),
                color=GRAY_B,
                dash_length=0.06,
                stroke_width=1.5,
            )
            dot = Dot(
                axes.c2p(*history[0]),
                color=color,
                radius=0.09,
            )
            initial_x, initial_value = history[0]
            readout = Text(
                f"step 0\nx = {initial_x:.2f}\nsin(x) = {initial_value:.2f}",
                font_size=15,
                color=color,
            ).move_to([center_x, -2.25, 0])

            axes_list.append(axes)
            dots.append(dot)
            readouts.append(readout)

            self.play(
                FadeIn(heading),
                Create(axes),
                Create(curve),
                FadeIn(minimum_line, minimum_marker, dot, readout),
                run_time=2,
            )

        for step in range(steps):
            animations = []
            segments = []
            for center_x, axes, dot, readout, history, color in zip(
                centers, axes_list, dots, readouts, histories, colors
            ):
                next_x, next_value = history[step + 1]
                next_point = axes.c2p(next_x, next_value)
                animations.append(
                    Transform(
                        readout,
                        Text(
                            f"step {step + 1}\nx = {next_x:.2f}\nsin(x) = {next_value:.2f}",
                            font_size=15,
                            color=color,
                        ).move_to([center_x, -2.25, 0]),
                    )
                )
                segments.append(
                    Line(
                        dot.get_center(),
                        next_point,
                        color=color,
                        stroke_width=2.5,
                    )
                )
                animations.append(dot.animate.move_to(next_point))

            self.add(*segments)
            self.play(*animations, run_time=0.35, rate_func=linear)

        note = Text(
            "The minimum is at x = -pi/2, where sin(x) = -1.",
            font_size=20,
        ).to_edge(DOWN, buff=0.2)
        self.play(FadeIn(note))
        self.wait(5)

if __name__ == '__main__':
    project_root = Path(__file__).resolve().parent.parent
    media_dir = project_root / "media"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "manim",
            "--media_dir",
            str(media_dir),
            # "-pql",
            str(Path(__file__).resolve()),
            "GradientDescentRates",
        ],
        cwd=project_root,
        check=True,
    )
    partial_root = media_dir / "videos" / Path(__file__).stem
    for partial_dir in partial_root.glob(
        "*/partial_movie_files/GradientDescentRates"
    ):
        shutil.rmtree(partial_dir)