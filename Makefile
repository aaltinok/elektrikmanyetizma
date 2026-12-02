.PHONY: install run test clean docker

install:
	pip install -r requirements.txt

run:
	streamlit run app/main.py

test:
	pytest tests/ -v

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +

docker:
	docker compose up --build
