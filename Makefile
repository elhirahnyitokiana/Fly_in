# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: eralaima <eralaima@student.42antananari    +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/10/22 09:45:48 by eralaima          #+#    #+#              #
#    Updated: 2026/11/05 16:17:56 by eralaima         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

.PHONY: install run debug clean lint lint-strict

MAIN = main

# Maps challenger
# MAP = maps/challenger/01_the_impossible_dream.txt

# Maps easy
# MAP = maps/easy/01_linear_path.txt
MAP = maps/easy/02_simple_fork.txt
# MAP = maps/easy/03_basic_capacity.txt

# Maps medium
# MAP = maps/medium/01_dead_end_trap.txt
# MAP = maps/medium/02_circular_loop.txt
# MAP = maps/medium/03_priority_puzzle.txt

# Maps hard
# MAP = maps/hard/01_maze_nightmare.txt
# MAP = maps/hard/02_capacity_hell.txt
# MAP = maps/hard/03_ultimate_challenge.txt

install:
	uv sync

run:
	uv run python3 -m  $(MAIN) $(MAP) --visual

debug:
	uv run python -m pdb -m $(MAIN) $(MAP)

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type d -name .mypy_cache -exec rm -rf {} +

lint:
	uv run flake8 . --exclude=.venv
	uv run mypy . --warn-return-any \
		--warn-unused-ignores \
		--ignore-missing-imports \
		--disallow-untyped-defs \
		--check-untyped-defs \
		--exclude '\.venv'

lint-strict:
	uv run --no-cache flake8 . --exclude=.venv
	uv run --no-cache mypy . --strict \
			--exclude '\.venv'
