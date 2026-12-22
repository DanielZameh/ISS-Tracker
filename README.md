# ISS Tracker

A command-line tool that follows the International Space Station and logs each position to SQLite.

![Example ISS Tracker output](docs/screenshot.png)

## What it does

- Reads the position from [Where the ISS at?](https://wheretheiss.at)
- Looks up the nearest place name with BigDataCloud
- Saves time, coordinates and place to `iss_tracker.db` in your home folder
- Keeps running through network errors

## Note

The screenshot uses sample coordinates.

## Run it

Requires Python 3.9 or later.

```bash
pip install -r requirements.txt
python iss.py --interval 10
```
