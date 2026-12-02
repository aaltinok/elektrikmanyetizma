# Kurulum

Gereksinimler: Python 3.10 veya üzeri (Docker için 3.11 imajı kullanılır).

## Yerel kurulum

```bash
git clone <depo-adresi> elektrik-manyetizma-lab
cd elektrik-manyetizma-lab
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
streamlit run app/main.py
```

Tarayıcıda <http://localhost:8501> adresi açılır. Kısayollar: `make install`, `make run`, `make test`
veya `scripts/setup.sh`, `scripts/run.sh`, `scripts/test.sh`.

## Conda

```bash
conda env create -f environment.yml
conda activate elektrik-manyetizma-lab
```

## Docker

```bash
docker compose up --build        # veya: make docker
```

## Sık karşılaşılan sorunlar

- **`ModuleNotFoundError: physics`** — uygulamayı proje kök dizininden başlatın (`streamlit run app/main.py`).
  Sayfalar kök dizini kendileri `sys.path`'e ekler; testler için `pytest.ini` yeterlidir.
- **Eski Streamlit** — `streamlit>=1.50` gerekir (`width="stretch"` parametresi için).
