import traceback
from fastapi import HTTPException, logger
from sqlalchemy import Integer, between, cast, and_, distinct, func, select, text, union_all as core_union_all
from app.models import TestResults

stack_trace = traceback.format_exc()


def get_cumulative_metrics_kpi_query(
    identifier_column: str = None,
    identifier_value: str = None,
    start_time: int = None,
    end_time: int = None,
):
    try:
        return select(
            func.count(TestResults.checksum).label("total_number_of_test"),
            cast(func.avg(TestResults.download_test_result), Integer).label(
                "download_result"
            ),
            cast(func.avg(TestResults.upload_test_result), Integer).label(
                "upload_result"
            ),
            cast(func.avg(TestResults.latency), Integer).label("latency"),
        ).where(
            identifier_column == identifier_value,
            TestResults.end_time.between(start_time, end_time),
        )

    except Exception as e:
        logger.error(f"error while query formating for kpi: {str(e)}\n{stack_trace}")
    raise HTTPException(
        status_code=500, detail=f"error while query formating for kpi : {str(e)}"
    )


def get_cumulative_metrics_device_info(
    identifier_column: str = None,
    identifier_value: str = None,
    start_time: int = None,
    end_time: int = None,
):
    try:
        stmnt1 = select(TestResults.gwr_state).where(
            and_(
                identifier_column == identifier_value,
                TestResults.end_time.between(start_time, end_time)
            )
        ).distinct()

        stmnt2 = select(TestResults.speed_tier).where(
            and_(
                identifier_column == identifier_value,
                TestResults.end_time.between(start_time, end_time)
            )
        ).distinct()

        stmnt3 = select(TestResults.firmware_version).where(
            and_(
                identifier_column == identifier_value,
                TestResults.end_time.between(start_time, end_time)
            )
        ).distinct()
        return stmnt1, stmnt2, stmnt3
    except Exception as e:
        logger.error(
            f"error while query formating for device info: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500,
        detail=f"error while query formating for device info : {str(e)}",
    )


def get_cumulative_graph(
    identifier_column: str = None,
    identifier_value: str = None,
    start_time: int = None,
    end_time: int = None,
    time_zone: str = None
):
    try:
        return select(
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
        ).where(
            and_(
                identifier_column == identifier_value,
                TestResults.end_time.between(start_time, end_time),
            )
        )
    except Exception as e:
        logger.error(
            f"error while query formating for line graph: {str(e)}\n{stack_trace}"
        )
    raise HTTPException(
        status_code=500, detail=f"error while query formating for line graph : {str(e)}"
    )
