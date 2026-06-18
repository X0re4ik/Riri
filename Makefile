.PHONY: run frontend test-validate test-find-user test-find-staff

run:
	uv run uvicorn src.main:app --reload

frontend:
	cd frontend && npm install && npm run dev

test-validate:
	uv run python -m live_test.validate

test-find-user:
	uv run pytest live_test/test_find_user.py -v

test-find-staff:
	uv run python -m live_test.find_staff
