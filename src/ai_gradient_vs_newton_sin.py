"""Animate gradient descent and Newton's method minimizing sin(x).

Run from the repository root with:
    python src/ai_gradient_vs_newton_sin.py
"""

import math
import shutil
import subprocess
import sys
from pathlib import Path

from manim import (
    Axes,
    BLUE,
    Circle,
    Create,
    DashedLine,
    Dot,
    DOWN,
    FadeIn,
    FadeOut,
    GRAY_B,
    GREEN,
    Line,
    MarkupText,
    RED,
    ReplacementTransform,
    RIGHT,
    Scene,
    Text,
    Transform,
    UP,
    WHITE,
    Write,
    VGroup,
    VMobject,
    YELLOW,
)


def gradient_descent_on_sin(
    start: float, learning_rate: float, steps: int
) -> list[tuple[float, float]]:
    """Return each (x, sin(x)) while minimizing sin(x)."""
    x = start
    history = [(x, math.sin(x))]

    for _ in range(steps):
        x -= learning_rate * math.cos(x)
        history.append((x, math.sin(x)))

    return history


def newton_minimize_sin(start: float, steps: int) -> list[tuple[float, float]]:
    """Minimize sin(x) with Newton updates on its first derivative."""
    x = start
    history = [(x, math.sin(x))]

    for _ in range(steps):
        second_derivative = -math.sin(x)
        if math.isclose(second_derivative, 0.0, abs_tol=1e-12):
            raise ValueError("Newton's method is undefined when sin(x) is zero.")
        x -= math.cos(x) / second_derivative
        history.append((x, math.sin(x)))

    return history


def sin_taylor_value(x0: float, x: float, order: int) -> float:
    """Evaluate the first- or second-order Taylor approximation to sin(x)."""
    delta = x - x0
    value = math.sin(x0) + math.cos(x0) * delta
    if order == 2:
        value -= 0.5 * math.sin(x0) * delta**2
    return value


def sin_taylor_curve(
    axes: Axes, x0: float, order: int, color, x_bounds: tuple[float, float]
) -> VMobject:
    """Draw the local first- or second-order Taylor approximation to sin(x)."""
    curve_bounds = (
        x_bounds
        if order == 2
        else (max(x_bounds[0], x0 - 0.3), min(x_bounds[1], x0 + 0.3))
    )
    return axes.plot(
        lambda x: sin_taylor_value(x0, x, order),
        x_range=curve_bounds,
        color=color,
        stroke_width=2.5,
    )


class GradientDescentVsNewton(Scene):
    """Compare first- and second-derivative updates from the same start."""

    def construct(self) -> None:
        title = Text("Minimizing sin(x): Gradient Descent vs. Newton", font_size=32)
        title.to_edge(UP, buff=0.2)
        self.play(Write(title))

        start = -1.0
        learning_rate = 0.1
        gradient_steps = 5
        newton_steps = 5
        histories = [
            gradient_descent_on_sin(start, learning_rate, gradient_steps),
            newton_minimize_sin(start, newton_steps),
        ]
        colors = [BLUE, RED]
        centers = [-3.45, 3.45]
        headings = [
            "Gradient Descent",
            "Newton's Method",
        ]

        axes_list: list[Axes] = []
        dots: list[Dot] = []
        readouts: list[Text] = []
        x_bounds = (-1.9, -0.85)
        y_bounds = (-1.05, -0.7)

        for index, (center_x, color, history) in enumerate(
            zip(centers, colors, histories)
        ):
            heading = Text(headings[index], font_size=22, color=color)
            heading.move_to([center_x, 2.45, 0])
            if index == 0:
                formula = MarkupText(
                    "x<sub>n+1</sub> = x<sub>n</sub> − "
                    "η cos(x<sub>n</sub>)",
                    font_size=30,
                )
            else:
                prefix = MarkupText(
                    "x<sub>n+1</sub> = x<sub>n</sub> −", font_size=30
                )
                numerator = MarkupText("cos(x<sub>n</sub>)", font_size=30)
                denominator = MarkupText("−sin(x<sub>n</sub>)", font_size=30)
                fraction_bar = Line(
                    [-0.5, 0, 0],
                    [0.5, 0, 0],
                    color=WHITE,
                    stroke_width=2,
                ).set_width(max(numerator.width, denominator.width) + 0.25)
                fraction = VGroup(numerator, fraction_bar, denominator).arrange(
                    DOWN, buff=0.04
                )
                formula = VGroup(prefix, fraction).arrange(RIGHT, buff=0.12)
            formula.scale_to_fit_width(4.9)
            formula.next_to(heading, DOWN, buff=0.1)
            approximation_label = Text(
                "Red: guess | Yellow: tangent prediction | Red outline: sin(next x)"
                if index == 0
                else "Red: current guess | Green: parabola min | Red outline: sin(next x)",
                font_size=12,
                color=WHITE,
            ).next_to(formula, DOWN, buff=0.08)
            axes = Axes(
                x_range=[x_bounds[0], x_bounds[1], 0.15],
                y_range=[y_bounds[0], y_bounds[1], 0.05],
                x_length=5.1,
                y_length=2.8,
                tips=False,
                axis_config={"color": GRAY_B, "include_numbers": False},
            ).move_to([center_x, -0.15, 0])
            curve = axes.plot(
                lambda x: math.sin(x),
                x_range=x_bounds,
                color=WHITE,
                stroke_width=3,
            )
            minimum_x = -math.pi / 2
            minimum_line = DashedLine(
                axes.c2p(minimum_x, -1),
                axes.c2p(minimum_x, y_bounds[1]),
                color=GRAY_B,
                dash_length=0.06,
                stroke_width=1.5,
            )
            minimum_marker = Dot(
                axes.c2p(minimum_x, -1), color=WHITE, radius=0.055
            )
            dot = Dot(axes.c2p(*history[0]), color=RED, radius=0.085)
            readout = Text(
                f"step 0  |  x = {history[0][0]:.3f}  |  sin(x) = {history[0][1]:.3f}",
                font_size=15,
                color=RED,
            ).move_to([center_x, -2.15, 0])

            axes_list.append(axes)
            dots.append(dot)
            readouts.append(readout)
            initial_animations = [
                FadeIn(heading, formula, approximation_label),
                Create(axes),
                Create(curve),
                FadeIn(minimum_line, minimum_marker, dot, readout),
            ]
            self.play(*initial_animations, run_time=1.5)

        for step in range(min(gradient_steps, newton_steps)):
            step_data = []
            for index, order, color in [(0, 1, YELLOW), (1, 2, GREEN)]:
                axes, dot, readout = axes_list[index], dots[index], readouts[index]
                current_x = histories[index][step][0]
                next_x, next_value = histories[index][step + 1]
                approximation = sin_taylor_curve(
                    axes, current_x, order=order, color=color, x_bounds=x_bounds
                )
                approximation_y = sin_taylor_value(current_x, next_x, order)
                prediction_marker = Dot(
                    axes.c2p(next_x, approximation_y),
                    color=color,
                    radius=0.07,
                )
                function_point = axes.c2p(next_x, next_value)
                function_marker = Circle(
                    radius=0.09,
                    color=RED,
                    stroke_width=2,
                    fill_opacity=0,
                ).move_to(function_point)
                next_dot = Dot(function_point, color=RED, radius=0.085)
                next_readout = Text(
                    f"step {step + 1}  |  x = {next_x:.3f}  |  sin(x) = {next_value:.3f}",
                    font_size=15,
                    color=RED,
                ).move_to(readout)
                step_data.append(
                    (
                        index,
                        dot,
                        readout,
                        approximation,
                        prediction_marker,
                        function_marker,
                        next_dot,
                        next_readout,
                    )
                )

            self.wait(0.3)
            self.play(
                *[Create(data[3]) for data in step_data],
                run_time=0.8,
            )
            self.wait(0.3)
            self.play(
                *[FadeIn(data[4]) for data in step_data],
                run_time=0.45,
            )
            self.wait(0.3)
            self.play(
                *[Create(data[5]) for data in step_data],
                run_time=0.55,
            )
            self.wait(0.45)
            self.play(
                *[
                    animation
                    for data in step_data
                    for animation in (
                        FadeOut(data[3], data[4], data[1]),
                        ReplacementTransform(data[5], data[6]),
                        Transform(data[2], data[7]),
                    )
                ],
                run_time=0.7,
            )
            for data in step_data:
                dots[data[0]] = data[6]

        note = Text(
            "Same starting point and objective; Newton reaches the minimum in fewer steps.",
            font_size=18,
        ).to_edge(UP, buff=0.2)
        self.play(Transform(title, note))
        self.wait(5)


if __name__ == "__main__":
    project_root = Path(__file__).resolve().parent.parent
    media_dir = project_root / "media"
    subprocess.run(
        [
            sys.executable,
            "-m",
            "manim",
            "--media_dir",
            str(media_dir),
            str(Path(__file__).resolve()),
            "GradientDescentVsNewton",
        ],
        cwd=project_root,
        check=True,
    )
    partial_root = media_dir / "videos" / Path(__file__).stem
    for partial_dir in partial_root.glob(
        "*/partial_movie_files/GradientDescentVsNewton"
    ):
        shutil.rmtree(partial_dir)
