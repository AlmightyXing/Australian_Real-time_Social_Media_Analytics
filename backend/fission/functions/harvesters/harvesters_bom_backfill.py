"""
COMP90024 Assignment 2 - Team 18
Team members:
- Xingyu Chen - 1690300
- Junwei Huang - 1696246
- Zijun Xing - 1659029
- Chenbing Zhao - 1681927
- Xiaohan Deng - 1166088
"""

import logging
import requests
import os
import csv
import io
import time
from datetime import datetime, timedelta

FISSION_ROUTER_URL = os.getenv("FISSION_ROUTER", "http://router.fission.svc.cluster.local")
INGEST_FUNCTION_PATH = "http://router.fission.svc.cluster.local/ingest-bom"
SERCH_LAST = 18

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%S'
)
logger = logging.getLogger(__name__)

logger.info(">>> [System] Weather Harvester Loading...")

class DataHarvester:
    def __init__(self):

        self.bom_stations = {
            "Melbourne": ["IDCJDW3033", 6],
            "Sydney": ["IDCJDW2124", 10],
            "Brisbane": ["IDCJDW4019", 9],
            "Hobart": ["IDCJDW7021", 9],
            "Perth": ["IDCJDW6111", 9]
        }

    def month_list_create(self, total_months):
        months = []
        cur_date = datetime(2026, 5, 1)
        for i in range(total_months):
            target_date = cur_date - timedelta(days = i*30)
            formatted_date = target_date.strftime("%Y%m")
            if formatted_date not in months:
                months.append(formatted_date)
        return months[:total_months]

    def fetch_history_weather(self):
        report = []
        months = self.month_list_create(SERCH_LAST)
        for city, data in self.bom_stations.items():
            cnt = 0
            code = data[0]
            sta = data[1]         
            try:
                for month_str in months:
                    url = f"http://www.bom.gov.au/climate/dwo/{month_str}/text/{code}.{month_str}.csv"
                    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                    response = requests.get(url, headers=headers, timeout=10)
                    if response.status_code == 404:
                        logger.warning(f"[Warning] Weather data for {city} in {month_str} doesn't exist.")
                        continue

                    response.raise_for_status()
                    content = response.text

                    file = io.StringIO(content)
                    reader = csv.reader(file)
                    raw_datas = list(reader)[sta:]

                    weather_date = []
                    dates = 0
                    for row in raw_datas:
                        standerdized_weather = {
                            "platform": "BoM Weather", 
                            "city": city,
                            "date": row[1],
                            "min_temp": row[2],
                            "max_temp": row[3],
                            "rain_mm": row[4]
                        }
                        weather_date.append(standerdized_weather)
                        dates += 1
                    
                    suc = self.ingest_data(city, month_str, weather_date)
                    if suc:
                        logger.info(f"Successfully fetched weather data for {city} in {month_str} for {dates} dates.")
                        cnt += 1
                    time.sleep(1.5)

            except Exception as e:
                err_msg = f"[Error] Failed fetching weather data for {city}: {e}"
                logger.error(err_msg)
            
            report.append(f"[{city}] Successfully fetch and ingest {cnt} months' weather data")
        return report

    def ingest_data(self, city, month, weather):
        if not weather:
            logger.warning("[Warning] No weather data.")
            return False
        try:
            response = requests.post(INGEST_FUNCTION_PATH, json=weather, timeout=30)
            if response.status_code == 201:
                logger.info(f"[Success] Weather data for {weather[0]['city']} has been ingested.")
                return True
            else:
                logger.error(f"[Failed] Failed to ingest weather data for {weather[0]['city']}: {response.text}")
                return False
        except Exception as e:
            logger.error(f"[Error] Failed to ingest weather for {city} in {month}: {e}")

def main():
    harvester = DataHarvester()
    report = []
    # ========== BoM Weather ==========
    try:
        logger.info("[Harvester] Start Fetching history data from BoM Weather...")
        report = harvester.fetch_history_weather()
    
    except Exception as e:
        bom_err = f"[Error]: BoM History Weather harvesting: {e}"
        logger.error(bom_err)

    logger.info(f"Job Finished Summary: {', '.join(report)}")
    return "\n".join(report), 200

if __name__ == "__main__":
    main()
