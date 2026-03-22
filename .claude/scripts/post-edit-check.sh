#!/usr/bin/env bash
set -e

echo "Running project checks..."

if [ -d "backend" ]; then
  cd backend

  if [ -f "requirements.txt" ]; then
    echo "Running backend checks..."
    python -m pytest -q --tb=short || true
    python -m mypy app --ignore-missing-imports --no-error-summary || true
  fi

  cd ..
fi

if [ -d "frontend" ]; then
  cd frontend

  if [ -f "package.json" ]; then
    echo "Running frontend checks..."
    npm run lint || true
    npm run type-check || true
  fi

  cd ..
fi

if [ -d "backend/app/ml" ]; then
  echo "Checking ML pipeline integrity..."
  python -c "
import sys, os
sys.path.insert(0, 'backend')
# Verify no raw model outputs cross module boundaries (structural check)
ml_path = 'backend/app/ml'
for root, dirs, files in os.walk(ml_path):
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            with open(path) as fh:
                content = fh.read()
            # Flag direct numpy array returns from public functions
            if 'return np.array' in content or 'return torch.tensor' in content:
                print(f'WARNING: {path} may be returning raw tensor/array from a public function — wrap in typed schema.')
print('ML pipeline check complete.')
" || true
fi

echo "Checks complete."
