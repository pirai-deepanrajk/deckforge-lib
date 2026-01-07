# DeckForge Core - Usage & Distribution Guide

This guide explains how to install and use the `deckforge-core` library in different environments.

## 1. Local Development Usage

If you are developing the library and want to use it in another local project, use **editable mode**. This ensures that any changes you make to the code are immediately reflected without reinstalling.

```bash
# Navigate to the deckforge-core directory
cd /path/to/deckforge-core

# Install in editable mode
pip install -e .
```

## 2. Installing from GitHub

You can install the library directly from a GitHub repository without publishing it to PyPI.

### Basic Installation
```bash
pip install git+https://github.com/your-username/deckforge-core.git
```

### From a Specific Branch
```bash
pip install git+https://github.com/your-username/deckforge-core.git@branch-name
```

### Including in `requirements.txt`
Add this line to your project's `requirements.txt`:
```text
deckforge-core @ git+https://github.com/your-username/deckforge-core.git
```

## 3. Publishing to PyPI

To make the library available via a simple `pip install deckforge-core`, you need to publish it to PyPI.

### Build the Package
First, ensure you have `build` and `twine` installed:
```bash
pip install build twine
```

Then, run the build command:
```bash
python3 -m build
```
This creates a `dist/` folder containing `.whl` and `.tar.gz` files.

### Upload to TestPyPI (Recommended first)
```bash
python3 -m twine upload --repository testpypi dist/*
```

### Upload to PyPI (Production)
```bash
python3 -m twine upload dist/*
```

## 4. Usage in Your Code
Once installed via any of the above methods, you can import it as usual:

```python
from deckforge_lib.database.session import get_engine
from deckforge_lib.queue.rabbitmq_service import RabbitMQService

# Your logic here
```
