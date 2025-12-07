# quant-lean-fx

[![Release](https://img.shields.io/github/v/release/zwglass/quant-lean-fx)](https://img.shields.io/github/v/release/zwglass/quant-lean-fx)
[![Build status](https://img.shields.io/github/actions/workflow/status/zwglass/quant-lean-fx/main.yml?branch=main)](https://github.com/zwglass/quant-lean-fx/actions/workflows/main.yml?query=branch%3Amain)
[![codecov](https://codecov.io/gh/zwglass/quant-lean-fx/branch/main/graph/badge.svg)](https://codecov.io/gh/zwglass/quant-lean-fx)
[![Commit activity](https://img.shields.io/github/commit-activity/m/zwglass/quant-lean-fx)](https://img.shields.io/github/commit-activity/m/zwglass/quant-lean-fx)
[![License](https://img.shields.io/github/license/zwglass/quant-lean-fx)](https://img.shields.io/github/license/zwglass/quant-lean-fx)

A FastAPI server connecting MetaTrader 5 with external applications.

- **Github repository**: <https://github.com/zwglass/quant-lean-fx/>
- **Documentation** <https://zwglass.github.io/quant-lean-fx/>

## Getting started with your project

### 1. Create a New Repository

First, create a repository on GitHub with the same name as this project, and then run the following commands:

```bash
git init -b master
git add .
git commit -m "init commit"
git git remote add origin https://github.com/zwglass/quant-lean-fx.git
# 如果存在使用修改 git remote set-url origin https://github.com/zwglass/quant-lean-fx.git
git push -u origin master
```

### 2. Set Up Your Development Environment

Then, install the environment and the pre-commit hooks with

```bash
make install
```

This will also generate your `uv.lock` file

### 3. Run the pre-commit hooks

Initially, the CI/CD pipeline might be failing due to formatting issues. To resolve those run:

```bash
uv run pre-commit run -a
```

### 4. Commit the changes

Lastly, commit the changes made by the two steps above to your repository.

```bash
git add .
git commit -m 'Fix formatting issues'
git push origin master
```

You are now ready to start development on your project!
The CI/CD pipeline will be triggered when you open a pull request, merge to main, or when you create a new release.

To finalize the set-up for publishing to PyPI, see [here](https://fpgmaas.github.io/cookiecutter-uv/features/publishing/#set-up-for-pypi).
For activating the automatic documentation with MkDocs, see [here](https://fpgmaas.github.io/cookiecutter-uv/features/mkdocs/#enabling-the-documentation-on-github).
To enable the code coverage reports, see [here](https://fpgmaas.github.io/cookiecutter-uv/features/codecov/).

## Releasing a new version



---

Repository initiated with [fpgmaas/cookiecutter-uv](https://github.com/fpgmaas/cookiecutter-uv).
