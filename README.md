# OpenCreator

OpenCreator is a local-first workspace for independent content creators and community managers. It brings campaign planning, content tracking, referral records, and basic performance reporting into one application.

## Features

- Create campaigns and track platform, status, start date, and notes.
- Add content items to campaigns and track publishing status.
- Record impressions, likes, comments, shares, and clicks for each post.
- View total performance metrics and an impressions-over-time chart.
- Filter content by campaign and publishing status.
- Record referral sources, referrals, and conversions.
- Export campaigns, content, and referral records as CSV files.
- Store workspace data in a local SQLite database.

## Run locally

Requires Python 3.10 or newer.

```bash
git clone https://github.com/Veeekthorr/opencreator.git
cd opencreator
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows:
# .venv\\Scripts\\activate
pip install -r requirements.txt
streamlit run app.py
```

The app creates `opencreator.db` in the working directory on first launch. The database is excluded from Git by `.gitignore`.

## Run tests

```bash
python -m unittest discover -s tests -v
```

## Privacy

The app is designed for local use and stores records in a SQLite database on the machine running it. It does not require an OpenCreator account or send data to an OpenCreator server. If you host the app elsewhere, check the hosting provider's data and storage policies.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Issues, bug reports, and focused pull requests are welcome.

## License

MIT. See [LICENSE](LICENSE).
