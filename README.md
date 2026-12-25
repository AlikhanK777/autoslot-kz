# AutoSlot KZ

Booking system for tire fitting and car wash in Astana. Capstone PA2.

    pip install -r requirements.txt
    python -m pytest -q
    python scripts/race_10000.py
    python -m autoslot.api        # website: http://127.0.0.1:8000 (Windows: run.bat)
    python -m autoslot.api --lan  # also opens from a phone in the same Wi-Fi (run_phone.bat); test data only

The report sources are in `docs/`. Diagram sources are in `docs/diagrams/`.

Prices in the demo: tire fitting from https://san-astana.kz/shinomontazh-v-astane-chto-vhodit-skolko-stoit/ (June 2026, midpoints), storage from tirepro.kz. Balancing and car wash are demo values.
