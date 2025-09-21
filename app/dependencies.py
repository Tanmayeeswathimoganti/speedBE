import time
from collections import defaultdict
from datetime import datetime, timedelta
from datetime import timezone
from typing import Optional

import jwt
import pytz
from asyncpg.pgproto.pgproto import timedelta
from dateutil.relativedelta import relativedelta
from fastapi import HTTPException
from jwt import PyJWTError
from pydantic import BaseModel

from app.logging.local_logging import stack_trace
from app.logging.logger import logger
from app.models import TestResultsTrendResponse
from config import config
from app.constants.netmetrics.recentmetricsdisplaynames import RECENT_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES, RECENT_NET_METRICS_KPI_DISPLAY_NAMES, RECENT_NET_METRICS_LINE_GRAPH_DISPLAY_NAMES
from app.constants.netmetrics.cumulativemetricsdisplaynames import CUMULATIVE_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES, CUMULATIVE_NET_METRICS_GRAPH_DISPLAY_NAMES, CUMULATIVE_NET_METRICS_KPI_DISPLAY_NAMES



class TokenData(BaseModel):
    username: Optional[str] = None


async def get_current_user(token: str):
    credentials_exception = HTTPException(
        status_code=401,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except jwt.ExpiredSignatureError as e:
        logger.error(f"Error while verifying JWT Token : {str(e)}")
        raise HTTPException(
            status_code=401,
            detail="Token expired",
            headers={"WWW-Authenticate": "Bearer"},
        )
    except PyJWTError as pe:
        logger.error(f"PyJWK Error: {str(pe)}")
        raise credentials_exception
    return username


async def check_authorization(authorization):
    try:
        token = authorization.split(" ")[1]
        current_user = await get_current_user(token)
        return current_user
    except Exception as e:
        logger.error(f"Error with authorization or retrieving current user: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=403, detail="Authentication Failed, Invalid token or user not found")


def format_date(date_obj) -> str:
    return date_obj.strftime("%m-%d-%Y")


def get_default_start_end_time():
    start_time = datetime.now().replace(hour=0, minute=0, second=0)
    start_time = int(start_time.timestamp())

    end_time = int(time.time())

    return start_time, end_time


def get_default_start_end_time_with_timezone(time_zone):
    start_time = datetime.now(pytz.timezone(time_zone)).replace(hour=0, minute=0, second=0)
    start_time = int(start_time.timestamp())

    end_time = int(datetime.now(pytz.timezone(time_zone)).timestamp())

    return start_time, end_time


def get_past_start_and_end_time_with_timezone(start_time: int, end_time: int, time_zone: str):
    start_time_dt = datetime.fromtimestamp(start_time, tz=pytz.timezone(time_zone))
    end_time_dt = datetime.fromtimestamp(end_time, tz=pytz.timezone(time_zone))

    n_days = (end_time_dt - start_time_dt).days + 1
    if end_time_dt - timedelta(days=n_days) > start_time_dt:
        n_days += 1

    past_start_time = start_time_dt - timedelta(days=n_days)
    past_end_time = end_time_dt - timedelta(days=n_days)

    return int(past_start_time.timestamp()), int(past_end_time.timestamp())


def get_period(start_time: int, end_time: int, time_zone):
    start_time_dt = datetime.fromtimestamp(start_time, tz=timezone.utc)
    end_time_dt = datetime.fromtimestamp(end_time, tz=timezone.utc)

    range_duration = end_time_dt - start_time_dt

    if range_duration <= timedelta(days=1):
        return 'hour'
    elif range_duration <= timedelta(days=60):
        return 'day'
    else:
        return 'month'


def generate_all_periods(start_time, end_time, period, time_zone):
    start_time_dt = datetime.fromtimestamp(start_time, tz=pytz.timezone(time_zone))
    end_time_dt = datetime.fromtimestamp(end_time, tz=pytz.timezone(time_zone))

    periods = []
    current = start_time_dt

    match period:
        case 'hour':
            delta = timedelta(hours=1)
            end_time_dt = end_time_dt - timedelta(hours=1)
        case 'day':
            delta = timedelta(days=1)
        case 'month':
            delta = relativedelta(months=1)

    while current <= end_time_dt:
        match period:
            case 'hour':
                periods.append(current.strftime("%H"))
            case 'day':
                periods.append(current.date().strftime("%m-%d-%Y"))
            case 'month':
                periods.append(current.strftime("%b %y"))
        current += delta

    return periods


def construct_response_test_results_trend(start_time, end_time, time_zone, results):
    try:
        response = {
            "data": []
        }

        period = get_period(start_time, end_time, time_zone)
        all_periods = generate_all_periods(start_time, end_time, period, time_zone)

        trend_data = defaultdict(lambda: {"period": [], "test_results_count": []})

        for entry in results:
            match period:
                case 'hour':
                    formatted_period = str(entry.period.strftime('%H'))
                case 'day':
                    formatted_period = str(entry.period.date().strftime("%m-%d-%Y"))
                case 'month':
                    formatted_period = str(entry.period.strftime("%b %y"))

            if formatted_period not in trend_data[entry.speed_tier]["period"]:
                trend_data[entry.speed_tier]["period"].append(formatted_period)
                trend_data[entry.speed_tier]["test_results_count"].append(entry.test_results_count)

        for speed_tier, data in trend_data.items():
            period_counts = dict(zip(data["period"], data["test_results_count"]))

            updated_periods = []
            updated_test_counts = []

            for period in all_periods:
                updated_periods.append(period)
                updated_test_counts.append(period_counts.get(period, 0))

            trend_data[speed_tier]["period"] = updated_periods
            trend_data[speed_tier]["test_results_count"] = updated_test_counts

        for speed_tier, data in trend_data.items():
            response["data"].append({
                "speed_tier": speed_tier,
                "period": data["period"],
                "test_results_count": data["test_results_count"]
            })

        return TestResultsTrendResponse(**response)
    except Exception as e:
        logger.error(f"Error while constructing Test Results trend data:\n{str(e)}\n{stack_trace}")
        raise HTTPException(status_code=500, detail=f"Error while constructing Test Results trend data")


def get_yesterday_start_end_time():
    past_start_time = (datetime.now() - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    past_start_time = int(past_start_time.timestamp())

    past_end_time = datetime.now().replace(hour=0, minute=0, second=0)
    past_end_time = int(past_end_time.timestamp())

    return past_start_time, past_end_time


def get_previous_start_and_end_time(start_time: int, end_time: int, timezone: str = "America/New_York"):
    start_time_dt = datetime.fromtimestamp(start_time, tz=pytz.UTC)
    end_time_dt = datetime.fromtimestamp(end_time, tz=pytz.UTC)

    # Calculate the duration in days
    n_days = (end_time_dt - start_time_dt).days + 1
    if end_time_dt - timedelta(days=n_days) > start_time_dt:
        n_days += 1

    # Calculate previous time range
    past_start_time = start_time_dt - timedelta(days=n_days)
    past_end_time = end_time_dt - timedelta(days=n_days)

    # Convert to desired timezone
    user_timezone = pytz.timezone(timezone)
    past_start_time = past_start_time.astimezone(user_timezone)
    past_end_time = past_end_time.astimezone(user_timezone)

    return past_start_time, past_end_time


def construct_response_test_metrics(current_metrics, time_diff, differences):
    """
    Constructs the response based on current and past metrics and differences.
    """
    try:
        # Calculate raw percentages
        passed_percentage = round(float(current_metrics.passed_percentage or 0), 2)
        slow_percentage = round(float(current_metrics.slow_percentage or 0), 2)
        failed_percentage = round(float(current_metrics.failed_percentage or 0), 2)

        # Normalize to ensure they sum to 100%
        total_percentage = passed_percentage + slow_percentage + failed_percentage
        if total_percentage != 100:
            # Calculate the difference and adjust the largest percentage
            difference = 100 - total_percentage
            if passed_percentage >= slow_percentage and passed_percentage >= failed_percentage:
                passed_percentage += difference
            elif slow_percentage >= passed_percentage and slow_percentage >= failed_percentage:
                slow_percentage += difference
            else:
                failed_percentage += difference

        response = {
            "data": [
                {
                    "current": {
                        "total_tests": int(
                            current_metrics.total_tests or 0),
                        "pass_percentage": round(float(passed_percentage), 2),
                        "slow_percentage": round(float(slow_percentage), 2),
                        "failed_percentage": round(float(failed_percentage), 2)
                    },
                    "past": {
                        "duration": time_diff,  # Use the formatted duration string
                        "differences": {
                            "total_tests_percentage": differences['total_tests_diff'],
                            "pass_percentage": differences['pass_diff'],
                            "slow_percentage": differences['slow_diff'],
                            "fail_percentage": differences['fail_diff'],
                        }
                    }
                }
            ]
        }

        return response
    except Exception as e:
        logger.error(f"Error while constructing response for test metrics:\n{str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="Error while constructing response for test metrics")



def construct_response_recent_net_metrics(result_kpi, result_device_info, result_line_graph):
    """
    Constructs the response based on recent identifier values.
    """
    try:
      columns_kpi = result_kpi.keys()
      rows_kpi = result_kpi.fetchall()

      kpi_data = [dict(zip(columns_kpi,row)) for row in rows_kpi]
          
      kpi_response = [{
          "displayName": RECENT_NET_METRICS_KPI_DISPLAY_NAMES.get(col, col),
          "value": next((row[col] for row in kpi_data if row.get(col) is not None), "")
      }
          for col in columns_kpi
          if col in RECENT_NET_METRICS_KPI_DISPLAY_NAMES
      ]

      columns_device_info = result_device_info.keys()
      rows_device_info = result_device_info.fetchall()

      device_info_data = [dict(zip(columns_device_info,row)) for row in rows_device_info]
      device_info_response = [{
          "displayName": RECENT_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES.get(col, col),
          "value": next((row[col] for row in device_info_data if row.get(col) is not None), "")
          }
          for col in columns_device_info
          if col in RECENT_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES
      ]


      rows_line_graph = result_line_graph.fetchall()
      columns_line_graph = result_line_graph.keys()

      # 1. Convert rows into a list of dicts with formatted time
      formatted_rows = []
      for row in rows_line_graph:
          row_dict = dict(zip(columns_line_graph, row))
          formatted_rows.append( {
              "time": datetime.strptime(str(row_dict["timeline"]), "%Y-%m-%d %H:%M:%S").strftime("%Y-%m-%dT%H:%M:%S"),
              **{key: row_dict[key] for key in columns_line_graph if key != "timeline"}
          })


      formatted_rows.sort(key=lambda x: x["time"])

      # 2. Create the trend list (Upload Speed User, Download Speed Threshold, etc.)
      trends = []
      for key in columns_line_graph:
          if key != "timeline":

              trends.append({
                  "displayName": RECENT_NET_METRICS_LINE_GRAPH_DISPLAY_NAMES.get(key, key),
                  "value": [[row["time"], row[key]] for row in formatted_rows]
              })


      response = {
            "data": {
                "kpiData": kpi_response,
                "deviceInfo": {
                "title":"Device Info",
                "details":  device_info_response
                },
                "speedTrend": trends
                }
        }
      return response
    except Exception as e:
        logger.error(f"Error while constructing response for net metrics:\n{str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="Error while constructing response for test metrics")

def construct_response_cumulative_net_metrics(result_kpi, result_device_info_gwr,result_device_info_speed_tier, result_device_info_firmware_version, result_line_graph):
    """
    Constructs the response based on recent identifier values.
    """
    try:
      columns_kpi = result_kpi.keys()
      rows_kpi = result_kpi.fetchall()

      kpi_data = [dict(zip(columns_kpi,row)) for row in rows_kpi]
          
      kpi_response = [{
          "displayName": CUMULATIVE_NET_METRICS_KPI_DISPLAY_NAMES.get(col, col),
          "value": next((row[col] for row in kpi_data if row.get(col) is not None), "")
      }
          for col in columns_kpi
          if col in CUMULATIVE_NET_METRICS_KPI_DISPLAY_NAMES
      ]

      rows_gwr = result_device_info_gwr.fetchall()
      rows_speed_tier = result_device_info_speed_tier.fetchall()
      rows_firm_version = result_device_info_firmware_version.fetchall()
      
      columns_gwr = result_device_info_gwr.keys()
      columns_speed_tier = result_device_info_speed_tier.keys()
      columns_firm_version = result_device_info_firmware_version.keys()
      
      data_gwr = [dict(zip(columns_gwr, row))for row in rows_gwr]
      data_speed_tier = [dict(zip(columns_speed_tier, row))for row in rows_speed_tier]
      data_firm_version = [dict(zip(columns_firm_version, row))for row in rows_firm_version]
      
      device_info_response = [{
          "displayName": CUMULATIVE_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES.get("gwr_state", "gwr_state"),
          "value": [row["gwr_state"] for row in data_gwr]
          },
                              {
          "displayName": CUMULATIVE_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES.get("speed_tier", "speed_tier"),
          "value": [row["speed_tier"] for row in data_speed_tier]
          },
                              {
          "displayName": CUMULATIVE_NET_METRICS_DEVICE_INFO_DISPLAY_NAMES.get("firmware_version", "firmware_version"),
          "value": [row["firmware_version"] for row in data_firm_version]
          }
         
      ]

      rows_line_graph = result_line_graph.fetchall()
      columns_line_graph = result_line_graph.keys()
      formatted_rows = []
      for row in rows_line_graph:
          row_dict = dict(zip(columns_line_graph, row))
          formatted_rows.append( {
              "time": datetime.strptime(str(row_dict["timeline"]), "%Y-%m-%d %H:%M:%S"),
              **{key: row_dict[key] for key in columns_line_graph if key != "timeline"}
          })


      formatted_rows.sort(key=lambda x: x["time"])

      # 2. Create the trend list (Upload Speed User, Download Speed Threshold, etc.)
      trends = []
      for key in columns_line_graph:
          if key != "timeline":

              trends.append({
                  "displayName": RECENT_NET_METRICS_LINE_GRAPH_DISPLAY_NAMES.get(key, key),
                  "value": [[row["time"], row[key]] for row in formatted_rows]
              })


      response = {
            "data": {
                "kpiData": kpi_response,
                "deviceInfo": {
                "title":"Device Info",
                "details":  device_info_response
                },
                "speedTrend": trends
                }
        }
      return response
    except Exception as e:
        logger.error(f"Error while constructing response for cumulative metrics:\n{str(e)} \n {stack_trace}")
    raise HTTPException(status_code=500, detail="Error while constructing response for cumulative metrics")
    