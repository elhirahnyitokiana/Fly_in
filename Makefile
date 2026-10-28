# **************************************************************************** #
#                                                                              #
#                                                         :::      ::::::::    #
#    Makefile                                           :+:      :+:    :+:    #
#                                                     +:+ +:+         +:+      #
#    By: eralaima <eralaima@student.42antananari    +#+  +:+       +#+         #
#                                                 +#+#+#+#+#+   +#+            #
#    Created: 2026/10/22 09:45:48 by eralaima          #+#    #+#              #
#    Updated: 2026/10/28 08:26:43 by eralaima         ###   ########.fr        #
#                                                                              #
# **************************************************************************** #

.PHONY: install run debug clean lint lint-strict

MAIN = main
MAP = maps/medium/01_dead_end_trap.txt

install:
	uv sync

run:
	uv run --no-cache python3 -m $(MAIN) $(MAP)

debug:
	uv run python -m pdb -m $(MAIN) maps/config.txt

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
