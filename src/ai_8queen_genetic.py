"""Solve the N-Queens problem with a genetic algorithm."""

from __future__ import annotations

import argparse
import random
from collections.abc import Sequence


Board = tuple[int, ...]
OffspringStep = tuple[
    Board,
    Board,
    Board,
    Board,
    tuple[int, int] | None,
    tuple[bool, ...],
    int,
    int,
]


def conflicts(board: Sequence[int]) -> int:
    """Return the number of pairs of queens sharing a diagonal."""
    return sum(
        abs(board[first] - board[second]) == second - first
        for first in range(len(board))
        for second in range(first + 1, len(board))
    )


def fitness(board: Sequence[int]) -> int:
    """Return the number of nonattacking queen pairs."""
    queen_pairs = len(board) * (len(board) - 1) // 2
    return queen_pairs - conflicts(board)


def _ordered_crossover(first: Board, second: Board, rng: random.Random) -> Board:
    """Combine two row permutations while preserving unique rows."""
    child, _ = _ordered_crossover_with_sources(first, second, rng)
    return child


def _ordered_crossover_with_sources(
    first: Board, second: Board, rng: random.Random
) -> tuple[Board, tuple[bool, ...]]:
    """Return a child and whether each gene came from the first parent."""
    size = len(first)
    start, end = sorted(rng.sample(range(size + 1), 2))
    child: list[int | None] = [None] * size
    sources: list[bool | None] = [None] * size
    child[start:end] = first[start:end]
    sources[start:end] = [True] * (end - start)

    second_parent_order = second[end:] + second[:end]
    remaining = [row for row in second_parent_order if row not in child]
    empty_positions = list(range(end, size)) + list(range(start))
    for position, row in zip(empty_positions, remaining):
        child[position] = row
        sources[position] = False

    return (
        tuple(row for row in child if row is not None),
        tuple(source is True for source in sources),
    )


def _mutate(board: Board, mutation_rate: float, rng: random.Random) -> Board:
    """Randomly swap two queen rows with the configured probability."""
    mutated, _ = _mutate_with_details(board, mutation_rate, rng)
    return mutated


def _mutate_with_details(
    board: Board, mutation_rate: float, rng: random.Random
) -> tuple[Board, tuple[int, int] | None]:
    """Return a mutated board and the swapped columns, if mutation occurred."""
    if len(board) > 1 and rng.random() < mutation_rate:
        first, second = rng.sample(range(len(board)), 2)
        mutated = list(board)
        mutated[first], mutated[second] = mutated[second], mutated[first]
        return tuple(mutated), (first, second)
    return board, None


class GeneticStepper:
    """Maintain a genetic-algorithm population one offspring at a time."""

    def __init__(
        self,
        size: int = 8,
        population_size: int = 200,
        max_generations: int = 1_000,
        mutation_rate: float = 0.15,
        seed: int | None = None,
    ) -> None:
        if size < 1:
            raise ValueError("size must be at least 1")
        if population_size < 3:
            raise ValueError("population_size must be at least 3")
        if max_generations < 0:
            raise ValueError("max_generations must not be negative")
        if not 0 <= mutation_rate <= 1:
            raise ValueError("mutation_rate must be between 0 and 1")

        self.size = size
        self.population_size = population_size
        self.max_generations = max_generations
        self.mutation_rate = mutation_rate
        self.rng = random.Random(seed)
        self.population = [
            tuple(self.rng.sample(range(size), size))
            for _ in range(population_size)
        ]
        self.generation = 0
        self.offspring: list[Board] = []
        self.last_step: OffspringStep | None = None
        self.population_lineage: list[OffspringStep | None] = [
            None
        ] * population_size
        self.offspring_lineage: list[OffspringStep] = []

    @property
    def best(self) -> Board:
        """Return the fittest candidate seen in the current generation."""
        return max((*self.population, *self.offspring), key=fitness)

    @property
    def displayed_members(self) -> list[tuple[Board, OffspringStep | None]]:
        """Return the members currently represented in the GUI."""
        if not self.offspring:
            return list(zip(self.population, self.population_lineage))

        elite_indices = sorted(
            range(len(self.population)),
            key=lambda index: fitness(self.population[index]),
            reverse=True,
        )[:2]
        members = [
            (self.population[index], self.population_lineage[index])
            for index in elite_indices
        ]
        members.extend(zip(self.offspring, self.offspring_lineage))
        return members

    @property
    def displayed_generation(self) -> int:
        """Return the generation represented by ``displayed_members``."""
        return self.generation + int(bool(self.offspring))

    @property
    def solved(self) -> bool:
        """Whether the current population contains a solution."""
        return conflicts(self.best) == 0

    def step(self) -> OffspringStep | None:
        """Create one child; return ``None`` when solved or out of generations."""
        if self.solved:
            return None
        if not self.offspring and self.generation >= self.max_generations:
            return None

        if len(self.offspring) == self.population_size - 2:
            if self.generation >= self.max_generations:
                return None
            elite_indices = sorted(
                range(len(self.population)),
                key=lambda index: fitness(self.population[index]),
                reverse=True,
            )[:2]
            self.population = [
                self.population[index] for index in elite_indices
            ] + self.offspring
            self.population_lineage = [
                self.population_lineage[index] for index in elite_indices
            ] + self.offspring_lineage
            self.offspring = []
            self.offspring_lineage = []
            self.generation += 1
            if self.solved:
                return None

        parent_a_index = max(
            (self.rng.randrange(len(self.population)) for _ in range(3)),
            key=lambda index: fitness(self.population[index]),
        )
        parent_b_index = max(
            (self.rng.randrange(len(self.population)) for _ in range(3)),
            key=lambda index: fitness(self.population[index]),
        )
        parent_a = self.population[parent_a_index]
        parent_b = self.population[parent_b_index]
        crossed, parent_a_sources = _ordered_crossover_with_sources(
            parent_a, parent_b, self.rng
        )
        child, swapped_columns = _mutate_with_details(
            crossed, self.mutation_rate, self.rng
        )
        self.offspring.append(child)
        self.last_step = (
            parent_a,
            parent_b,
            crossed,
            child,
            swapped_columns,
            parent_a_sources,
            parent_a_index,
            parent_b_index,
        )
        self.offspring_lineage.append(self.last_step)
        return self.last_step


def solve_queens(
    size: int = 8,
    population_size: int = 200,
    max_generations: int = 1_000,
    mutation_rate: float = 0.15,
    seed: int | None = None,
) -> Board | None:
    """Find a solution, or return ``None`` if the generation limit is reached.

    Each candidate is a permutation: its index is a column and its value is
    the row containing that column's queen. This guarantees one queen per row
    and column; fitness then counts the remaining nonattacking pairs.
    """
    if size < 1:
        raise ValueError("size must be at least 1")
    if population_size < 2:
        raise ValueError("population_size must be at least 2")
    if max_generations < 0:
        raise ValueError("max_generations must not be negative")
    if not 0 <= mutation_rate <= 1:
        raise ValueError("mutation_rate must be between 0 and 1")
    if size in (2, 3):
        return None

    rng = random.Random(seed)
    population = [
        tuple(rng.sample(range(size), size)) for _ in range(population_size)
    ]
    target_fitness = size * (size - 1) // 2

    for _ in range(max_generations + 1):
        population.sort(key=fitness, reverse=True)
        if fitness(population[0]) == target_fitness:
            return population[0]

        next_population = population[:2]
        while len(next_population) < population_size:
            parent_a, parent_b = (
                max(
                    (rng.choice(population) for _ in range(3)),
                    key=fitness,
                )
                for _ in range(2)
            )
            child = _ordered_crossover(parent_a, parent_b, rng)
            next_population.append(_mutate(child, mutation_rate, rng))
        population = next_population

    return None


def launch_gui(
    size: int = 8,
    population_size: int = 200,
    max_generations: int = 1_000,
    mutation_rate: float = 0.15,
    seed: int | None = None,
) -> None:
    """Open a Tkinter interface for exploring genetic-algorithm populations."""
    import tkinter as tk
    from tkinter import messagebox, ttk

    if size < 1:
        raise ValueError("size must be at least 1")

    root = tk.Tk()
    root.title(f"{size}-Queens Genetic Algorithm")
    root.resizable(False, False)

    main = ttk.Frame(root, padding=14)
    main.grid(row=0, column=0, sticky="nsew")
    cell_size = min(60, max(36, 480 // size))
    board_width = cell_size * size
    label_margin = 28
    board_canvas = tk.Canvas(
        main,
        width=board_width + label_margin,
        height=board_width + label_margin,
        highlightthickness=0,
    )
    board_canvas.grid(row=0, column=0, rowspan=8, padx=(0, 18), sticky="n")

    info = ttk.Frame(main)
    info.grid(row=0, column=1, sticky="nw")
    generation_var = tk.StringVar()
    candidate_var = tk.StringVar()
    fitness_var = tk.StringVar()
    encoding_var = tk.StringVar()
    status_var = tk.StringVar()
    ttk.Label(info, text="Genetic algorithm settings", font=("", 11, "bold")).grid(
        row=0, column=0, columnspan=2, sticky="w"
    )
    ttk.Label(info, text="Population size").grid(row=1, column=0, sticky="w")
    population_entry = ttk.Entry(info, width=12)
    population_entry.insert(0, str(population_size))
    population_entry.grid(row=1, column=1, padx=(8, 0), sticky="w")
    ttk.Label(info, text="Maximum generations").grid(row=2, column=0, sticky="w")
    generations_entry = ttk.Entry(info, width=12)
    generations_entry.insert(0, str(max_generations))
    generations_entry.grid(row=2, column=1, padx=(8, 0), sticky="w")
    ttk.Label(info, text="Mutation rate (0-1)").grid(row=3, column=0, sticky="w")
    mutation_entry = ttk.Entry(info, width=12)
    mutation_entry.insert(0, str(mutation_rate))
    mutation_entry.grid(row=3, column=1, padx=(8, 0), sticky="w")
    start_button = ttk.Button(info, text="Start / restart", command=lambda: start_run())
    start_button.grid(row=4, column=0, columnspan=2, pady=(6, 12), sticky="w")

    ttk.Separator(info).grid(row=5, column=0, columnspan=2, sticky="ew", pady=(0, 8))
    ttk.Label(info, text="Currently Viewing:", font=("", 11, "bold")).grid(
        row=6, column=0, columnspan=2, sticky="w"
    )
    ttk.Label(info, textvariable=generation_var).grid(
        row=7, column=0, columnspan=2, pady=(2, 4), sticky="w"
    )
    ttk.Label(info, text="Member:").grid(row=8, column=0, sticky="w")
    candidate_box = ttk.Combobox(
        info, textvariable=candidate_var, state="disabled", width=24
    )
    candidate_box.grid(row=8, column=1, padx=(8, 0), sticky="w")
    best_button = ttk.Button(
        info, text="Show current generation best", state="disabled"
    )
    best_button.grid(row=9, column=0, columnspan=2, pady=(6, 10), sticky="w")
    ttk.Label(info, textvariable=fitness_var).grid(
        row=10, column=0, columnspan=2, sticky="w"
    )
    ttk.Label(info, text="Encoding:").grid(
        row=11, column=0, columnspan=2, pady=(8, 0), sticky="w"
    )
    ttk.Label(info, textvariable=encoding_var, font=("Consolas", 12)).grid(
        row=12, column=0, columnspan=2, pady=(2, 8), sticky="w"
    )
    ttk.Label(info, text="Encoding history (green = Parent A; red = Parent B; blue = mutation)").grid(
        row=13, column=0, columnspan=2, pady=(4, 2), sticky="w"
    )
    details = tk.Text(
        info, width=58, height=11, wrap="none", font=("Consolas", 10), state="disabled"
    )
    details.grid(row=14, column=0, columnspan=2, sticky="ew")
    ttk.Label(info, textvariable=status_var, wraplength=420).grid(
        row=15, column=0, columnspan=2, pady=(8, 0), sticky="w"
    )

    stepper: GeneticStepper | None = None

    def conflicting_columns(board: Board) -> set[int]:
        marked: set[int] = set()
        for first in range(size):
            for second in range(first + 1, size):
                if abs(board[first] - board[second]) == second - first:
                    marked.update((first, second))
        return marked

    def draw_board(board: Board | None) -> None:
        board_canvas.delete("all")
        if board is None:
            for column in range(size):
                x = label_margin + (column + 0.5) * cell_size
                board_canvas.create_text(
                    x, label_margin / 2, text=str(column + 1), fill="#263238"
                )
            for row in range(size):
                for column in range(size):
                    x1 = label_margin + column * cell_size
                    y1 = label_margin + row * cell_size
                    color = "#f0d9b5" if (row + column) % 2 == 0 else "#779556"
                    board_canvas.create_rectangle(
                        x1, y1, x1 + cell_size, y1 + cell_size,
                        fill=color, outline="",
                    )
            return

        bad_columns = conflicting_columns(board)
        for row in range(size):
            for column in range(size):
                x1 = label_margin + column * cell_size
                y1 = label_margin + row * cell_size
                x2, y2 = x1 + cell_size, y1 + cell_size
                color = "#f0d9b5" if (row + column) % 2 == 0 else "#779556"
                board_canvas.create_rectangle(
                    x1, y1, x2, y2, fill=color, outline=""
                )
        for column in range(size):
            x = label_margin + (column + 0.5) * cell_size
            board_canvas.create_text(
                x, label_margin / 2, text=str(column + 1), fill="#263238"
            )
        for first in range(size):
            for second in range(first + 1, size):
                if abs(board[first] - board[second]) == second - first:
                    board_canvas.create_line(
                        label_margin + (first + 0.5) * cell_size,
                        label_margin + (board[first] + 0.5) * cell_size,
                        label_margin + (second + 0.5) * cell_size,
                        label_margin + (board[second] + 0.5) * cell_size,
                        fill="#e63946",
                        width=2,
                    )
        for column, queen_row in enumerate(board):
            board_canvas.create_text(
                label_margin + (column + 0.5) * cell_size,
                label_margin + (queen_row + 0.5) * cell_size,
                text="Q",
                font=("Segoe UI", max(16, cell_size // 2), "bold"),
                fill="#d62828" if column in bad_columns else "#1d2733",
            )

    def set_details(lines: Sequence[str]) -> None:
        details.configure(state="normal")
        details.delete("1.0", tk.END)
        for line in lines:
            details.insert(tk.END, line + "\n")
        details.configure(state="disabled")

    def set_encoding_history(step: OffspringStep | None) -> None:
        details.configure(state="normal")
        details.delete("1.0", tk.END)
        details.tag_configure("parent_a", foreground="#16803c")
        details.tag_configure("parent_b", foreground="#c62828")
        details.tag_configure("mutation", foreground="#1769d2", font=("Consolas", 10, "bold"))
        if step is None:
            message = (
                "Initial generation; no parent history."
                if stepper is None or stepper.displayed_generation == 0
                else "Elite carried forward; no new creation this generation."
            )
            details.insert(tk.END, message + "\n")
        else:
            (
                parent_a,
                parent_b,
                crossed,
                child,
                swapped,
                parent_a_sources,
                parent_a_index,
                parent_b_index,
            ) = step
            mutation_columns = set(swapped or ())
            parent_generation = stepper.displayed_generation - 1

            def insert_encoding(
                title: str,
                values: Board,
                source_a: tuple[bool, ...] | None = None,
                mutated: set[int] | None = None,
                default_tag: str | None = None,
            ) -> None:
                details.insert(tk.END, f"{title:<17}")
                for index, value in enumerate(values):
                    tag = (
                        "mutation" if mutated and index in mutated
                        else "parent_a" if source_a and source_a[index]
                        else "parent_b" if source_a is not None
                        else default_tag
                    )
                    details.insert(tk.END, f"{value + 1:2d}", tag or ())
                    details.insert(tk.END, ", " if index < len(values) - 1 else "\n")

            insert_encoding(
                f"Parent A (Gen {parent_generation}, Member {parent_a_index + 1}):",
                parent_a,
                default_tag="parent_a",
            )
            insert_encoding(
                f"Parent B (Gen {parent_generation}, Member {parent_b_index + 1}):",
                parent_b,
                default_tag="parent_b",
            )
            insert_encoding("Crossover:", crossed, source_a=parent_a_sources)
            insert_encoding(
                "After mutation:",
                child,
                source_a=parent_a_sources,
                mutated=mutation_columns,
            )
        details.configure(state="disabled")

    def show_board(
        board: Board | None,
        message: str = "",
        lineage: OffspringStep | None = None,
    ) -> None:
        draw_board(board)
        if board is None:
            generation_var.set("Generation: --/--")
            fitness_var.set("")
            encoding_var.set("")
            status_var.set(message)
            set_details(["The board is empty until a population is created."])
            return

        if stepper is None:
            return
        generation_var.set(
            f"Generation: {stepper.displayed_generation}/{stepper.max_generations}"
        )
        count = conflicts(board)
        fitness_var.set(
            f"Fitness: {fitness(board)}/{size * (size - 1) // 2}"
            + (f" ({count} conflicting pairs)" if count else "")
        )
        encoding_var.set(", ".join(str(row + 1) for row in board))
        status_var.set(message)
        set_encoding_history(lineage)

    def selected_candidate(_event: object | None = None) -> None:
        if _event is None or stepper is None or not candidate_var.get():
            return
        index = int(candidate_var.get().rsplit(" ", 1)[1]) - 1
        members = stepper.displayed_members
        if 0 <= index < len(members):
            board, lineage = members[index]
            show_board(board, lineage=lineage)

    def update_candidate_choices() -> None:
        if stepper is None:
            return
        candidate_box.configure(
            values=tuple(
                f"Member {index}"
                for index in range(1, len(stepper.displayed_members) + 1)
            )
        )

    def select_candidate(
        index: int,
    ) -> None:
        if stepper is None:
            return
        board, lineage = stepper.displayed_members[index]
        candidate_var.set(f"Member {index + 1}")
        show_board(board, lineage=lineage)

    def show_best() -> None:
        if stepper is None:
            return
        update_candidate_choices()
        index = max(
            range(len(stepper.displayed_members)),
            key=lambda member_index: fitness(
                stepper.displayed_members[member_index][0]
            ),
        )
        select_candidate(index)

    def next_step() -> None:
        if stepper is None:
            return
        step = stepper.step()
        update_candidate_choices()
        if step is None:
            if stepper.solved:
                show_best()
                status_var.set("A solution has been found.")
            else:
                status_var.set("Generation limit reached; start a new run to try again.")
            next_button.configure(
                state="disabled" if stepper.solved or stepper.generation >= stepper.max_generations else "normal"
            )
            return

        update_candidate_choices()
        select_candidate(len(stepper.displayed_members) - 1)
        if stepper.solved:
            status_var.set("A solution has been found in the current generation.")
            next_button.configure(state="disabled")

    def start_run() -> None:
        nonlocal stepper
        try:
            population_size = int(population_entry.get())
            max_generations = int(generations_entry.get())
            mutation_rate = float(mutation_entry.get())
            stepper = GeneticStepper(
                size=size,
                population_size=population_size,
                max_generations=max_generations,
                mutation_rate=mutation_rate,
                seed=seed,
            )
        except ValueError as error:
            messagebox.showerror("Invalid settings", str(error), parent=root)
            return
        candidate_box.configure(state="readonly")
        update_candidate_choices()
        candidate_var.set("Member 1")
        best_button.configure(state="normal", command=show_best)
        next_button.configure(state="normal")
        show_board(stepper.population[0], lineage=stepper.population_lineage[0])

    candidate_box.bind("<<ComboboxSelected>>", selected_candidate)

    next_button = ttk.Button(info, text="Next offspring", command=next_step, state="disabled")
    next_button.grid(row=16, column=0, columnspan=2, pady=(10, 0), sticky="w")

    draw_board(None)
    show_board(None)
    root.update_idletasks()
    root.geometry(f"{root.winfo_reqwidth()}x{root.winfo_reqheight()}")
    root.mainloop()


def print_board(board: Sequence[int]) -> None:
    """Print a board using Q for a queen and . for an empty square."""
    for queen_row in range(len(board)):
        print(" ".join("Q" if row == queen_row else "." for row in board))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=8, help="board width and height")
    parser.add_argument(
        "--population", type=int, default=10, help="number of candidates per generation"
    )
    parser.add_argument(
        "--generations", type=int, default=100, help="maximum generations to run"
    )
    parser.add_argument(
        "--mutation-rate", type=float, default=0.15, help="probability of swapping two queens"
    )
    parser.add_argument("--seed", type=int, help="random seed for reproducible runs")
    parser.add_argument(
        "--gui", action="store_true", help="open the Tkinter step-through interface"
    )
    args = parser.parse_args()

    try:
        if args.gui:
            launch_gui(
                size=args.size,
                population_size=args.population,
                max_generations=args.generations,
                mutation_rate=args.mutation_rate,
                seed=args.seed,
            )
            return 0
        solution = solve_queens(
            size=args.size,
            population_size=args.population,
            max_generations=args.generations,
            mutation_rate=args.mutation_rate,
            seed=args.seed,
        )
    except ValueError as error:
        parser.error(str(error))

    if solution is None:
        print(f"No solution found for size {args.size} within {args.generations} generations.")
        return 1

    print(f"Found a {args.size}x{args.size} solution:")
    print_board(solution)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())