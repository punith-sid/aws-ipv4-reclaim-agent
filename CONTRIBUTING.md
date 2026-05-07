# Contributing

Thanks for your interest. This project is in early development — issues, PRs, and design feedback are all welcome.

## Development setup

```bash
git clone https://github.com/OWNER/aws-ipv4-reclaim-agent.git
cd aws-ipv4-reclaim-agent

python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate

pip install -e ".[dev]"
pre-commit install
```

## Before opening a PR

```bash
ruff check src tests
ruff format --check src tests
pytest -q
```

CI runs the same checks plus a `bandit` security scan.

## Branching / commits

- Create a feature branch off `main`: `git checkout -b feat/short-description`
- Use [Conventional Commits](https://www.conventionalcommits.org/) (`feat:`, `fix:`, `docs:`, `chore:`, `test:`, `refactor:`)
- Keep commits small and reviewable. Avoid 5,000-line dumps — prefer a series of focused commits.

## Reporting security issues

Please **do not** open a public issue for security vulnerabilities. Email the maintainer instead.

## Code of conduct

Be respectful. Assume good faith. We follow the [Contributor Covenant](https://www.contributor-covenant.org/version/2/1/code_of_conduct/).
