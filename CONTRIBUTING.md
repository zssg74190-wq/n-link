# Contributing to N-LINK

Thank you for your interest in improving N-LINK! This document provides guidelines for contributing.

## Getting Started

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Make your changes
4. Test locally (see below)
5. Submit a pull request

## Development Setup

### Host Software (Python)

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# .venv\Scripts\activate   # Windows

pip install -r host/requirements.txt
python host/sonic.py
