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

FISSION_ROUTER_URL = os.getenv("FISSION_ROUTER", "http://router.fission.svc.cluster.local")
INGEST_FUNCTION_PATH = "http://router.fission.svc.cluster.local/ingest-data" 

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
            "Melbourne": "http://www.bom.gov.au/climate/dwo/202605/text/IDCJDW3050.202605.csv",
            "Sydney": "http://www.bom.gov.au/climate/dwo/202605/text/IDCJDW2124.202605.csv",
            "Brisbane": "http://www.bom.gov.au/climate/dwo/202605/text/IDCJDW4019.202605.csv",
            "Hobart": "http://www.bom.gov.au/climate/dwo/202605/text/IDCJDW7021.202605.csv",
            "Perth": "http://www.bom.gov.au/climate/dwo/202605/text/IDCJDW6111.202605.csv"
        }

    def fetch_bom_weather(self):
        weather = []
        for city, url in self.bom_stations.items():
            try:
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
                response = requests.get(url, headers=headers, timeout=10)
                response.raise_for_status()

                content = response.text

                file = io.StringIO(content)
                reader = csv.reader(file)
                raw_datas = list(reader)[9:]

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
                
                weather.append(weather_date)
                logger.info(f"Successfully fetched weather data for {city} for {dates} dates.")

            except Exception as e:
                err_msg = f"Error fetching weather data for {city}: {e}"
                logger.error(err_msg)

        return weather
    
def main():
    harvester = DataHarvester()
    report = []
    # ========== BoM Weather ==========
    try:
        logger.info("[Harvester] Start Fetching data from BoM Weather...")
        weather_posts = harvester.fetch_bom_weather()

        for weather in weather_posts:
            response = requests.post(INGEST_FUNCTION_PATH, json=weather, timeout=30)
            if response.status_code == 201:
                logger.info(f"[Success]: Weather data for {weather[0]['city']} has been ingested.")
            else:
                logger.error(f"Failed to ingest weather data for {weather[0]['city']}: {response.text}")

        report.append(f"[BoM Weather]: Fetched weather data for {len(weather_posts)} cities")
    
    except Exception as e:
        bom_err = f"[Error]: BoM Weather harvesting: {e}"
        logger.error(bom_err)
        report.append(bom_err)

    logger.info(f"Job Finished Summary: {', '.join(report)}")
    return "\n".join(report), 200

if __name__ == "__main__":
    main()
