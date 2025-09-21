import traceback
from time import timezone
from app.database import logger

from fastapi import HTTPException, logger
from sqlalchemy import Integer, between, cast, desc, func, select, and_, Date
from app.models import TestResults

stack_trace = traceback.format_exc()


def get_recent_metrics_kpi_query(
    identifier_column: str = None, identifier_value: str = None
):
    try:
        return (
            select(
                TestResults.end_time.label("recent_test_date"),
                cast(func.round(TestResults.download_test_result), Integer).label(
                    "download_test_result"
                ),
                cast(func.round(TestResults.upload_test_result), Integer).label(
                    "upload_test_result"
                ),
                cast(func.round(TestResults.latency), Integer).label("latency"),
                TestResults.router_model,
                TestResults.server_location,
            )
            .where(identifier_column == identifier_value)
            .order_by(desc(TestResults.end_time))
            .limit(1)
        )

    except Exception as e:
        logger.error(f"error while query formating for kpi: {str(e)}\n{stack_trace}")
        raise HTTPException(
            status_code=500, detail=f"error while query formating for kpi : {str(e)}"
        )


def get_recent_metrics_device_info(
    identifier_column: str = None, identifier_value: str = None
):
    try:

        return (
            select(
                TestResults.device_ip_address,
                TestResults.serial_number,
                TestResults.customer_id,
                TestResults.gwr,
                TestResults.speed_tier,
                TestResults.server_location,
                TestResults.client_location,
                TestResults.system_name,
                TestResults.firmware_version,
                TestResults.data_source,
                TestResults.olt_model,
                TestResults.test_result_status,
            )
            .where(identifier_column == identifier_value)
            .order_by(desc(TestResults.end_time))
            .limit(1)
        )

    except Exception as e:
        logger.error(
            f"error while query formating for device info: {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=500,
            detail=f"error while query formating for device info : {str(e)}",
        )


def get_recent_linegraph(
    identifier_column: str = None, identifier_value: str = None, time_zone: str = None
):
    try:
        latest_date_subquery = (
            select(func.max(cast(func.to_timestamp(TestResults.end_time), Date)))
            .where(identifier_column == identifier_value)
            .scalar_subquery()
        )

        return (
            select(
                func.timezone(time_zone, func.to_timestamp(TestResults.end_time)).label(
                    "timeline"
                ),
                TestResults.upload_speed,
                cast(func.round(TestResults.upload_test_result), Integer).label(
                    "upload_test_result"
                ),
                TestResults.download_speed,
                cast(func.round(TestResults.download_test_result), Integer).label(
                    "download_test_result"
                ),
            )
            .where(
                and_(
                    identifier_column == identifier_value,
                    cast(func.to_timestamp(TestResults.end_time), Date)
                    == latest_date_subquery,
                )
            )
            .order_by(desc(TestResults.end_time))
        )
    except Exception as e:
        logger.error(
            f"error while query formating for line graph: {str(e)}\n{stack_trace}"
        )
        raise HTTPException(
            status_code=500,
            detail=f"error while query formating for line graph : {str(e)}",
        )
