"""Log the live position of the International Space Station to SQLite."""
import argparse
import asyncio
import os
import sqlite3
import time

import aiohttp

ISS_API = "https://api.wheretheiss.at/v1/satellites/25544"
GEO_API = "https://api.bigdatacloud.net/data/reverse-geocode-client"
DB_NAME = os.path.join(os.path.expanduser("~"), "iss_tracker.db")

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tracking_data (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time_stamp TEXT,
            lat REAL,
            lon REAL,
            location_desc TEXT
        )
    """)
    conn.commit()
    conn.close()

async def get_location_name(session, lat, lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "localityLanguage": "en"
    }
    try:
        async with session.get(GEO_API, params=params, timeout=aiohttp.ClientTimeout(total=3)) as resp:
            if resp.status == 200:
                data = await resp.json()
                
                city = data.get("city")
                country = data.get("countryName")
                locality = data.get("locality")

                if city and country:
                    return f"{city}, {country}"
                elif locality:
                    return locality
                elif country:
                    return country
                    
                return "Over the Ocean / Open Sea"
    except Exception:
        return "Unknown location (API Timeout)"
    return "Unknown location"

async def run_tracker(interval):
    init_db()
    print("Starting the tracker... Press Ctrl+C to stop.")
    async with aiohttp.ClientSession() as session:
        while True:
            try:
                async with session.get(ISS_API, timeout=aiohttp.ClientTimeout(total=5)) as r:
                    if r.status == 200:
                        data = await r.json()
                    else:
                        print("API error, waiting a bit...")
                        await asyncio.sleep(5)
                        continue
            except Exception as e:
                print(f"Network hiccup: {e}")
                await asyncio.sleep(5)
                continue

            lat = data["latitude"]
            lon = data["longitude"]
            now = time.strftime("%Y-%m-%d %H:%M:%S")
            
            place = await get_location_name(session, lat, lon)
            
            conn = sqlite3.connect(DB_NAME)
            conn.execute(
                "INSERT INTO tracking_data (time_stamp, lat, lon, location_desc) VALUES (?, ?, ?, ?)",
                (now, lat, lon, place)
            )
            conn.commit()
            conn.close()
            
            print(f"[{now}] ISS is at {lat:.4f}, {lon:.4f} -> {place}")
            await asyncio.sleep(interval)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--interval", type=float, default=5, help="seconds between readings (default: 5)")
    args = parser.parse_args()
    try:
        asyncio.run(run_tracker(max(1, args.interval)))
    except KeyboardInterrupt:
        print("\nTracker stopped. See ya!")
