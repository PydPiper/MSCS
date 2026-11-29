"""Solve the N-Queens problem with a genetic algorithm."""

from __future__ import annotations

import argparse
import random
from collections.abc import Sequence


Board = tuple[int, ...]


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
    size = len(first)
    start, end = sorted(rng.sample(range(size + 1), 2))
    child: list[int | None] = [None] * size
    child[start:end] = first[start:end]

    remaining = [row for row in second if row not in child]
    empty_positions = list(range(end, size)) + list(range(start))
    for position, row in zip(empty_positions, remaining):
        child[position] = row

    return tuple(row for row in child if row is not None)


def _mutate(board: Board, mutation_rate: float, rng: random.Random) -> Board:
    """Randomly swap two queen rows with the configured probability."""
    if len(board) > 1 and rng.random() < mutation_rate:
        first, second = rng.sample(range(len(board)), 2)
        mutated = list(board)
        mutated[first], mutated[second] = mutated[second], mutated[first]
        return tuple(mutated)
    return board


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


def print_board(board: Sequence[int]) -> None:
    """Print a board using Q for a queen and . for an empty square."""
    for queen_row in range(len(board)):
        print(" ".join("Q" if row == queen_row else "." for row in board))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--size", type=int, default=8, help="board width and height")
    parser.add_argument(
        "--population", type=int, default=200, help="number of candidates per generation"
    )
    parser.add_argument(
        "--generations", type=int, default=1_000, help="maximum generations to run"
    )
    parser.add_argument(
        "--mutation-rate", type=float, default=0.15, help="probability of swapping two queens"
    )
    parser.add_argument("--seed", type=int, help="random seed for reproducible runs")
    args = parser.parse_args()

    try:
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