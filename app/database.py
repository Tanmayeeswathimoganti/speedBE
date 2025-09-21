import asyncio
import traceback
from datetime import datetime, timedelta, timezone

import pytz
from fastapi import HTTPException
from fastapi.encoders import jsonable_encoder
from passlib.context import CryptContext
from pytz import timezone
from sqlalchemy import asc, distinct, null, update
from sqlalchemy import select, URL, func, case, and_, between
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.dependencies import get_period
from app.logging.logger import logger
from app.models import User, UserFilterResponse, TestResults, FWATestResults
from app.models_definitions.roles import Roles
from app.models_definitions.team import Team
from app.models_definitions.teamrolemap import TeamRoleMap
from app.models_definitions.users import Users
from app.queries.netmetrics.cumulativemetricsquery import get_cumulative_graph, get_cumulative_metrics_device_info, get_cumulative_metrics_kpi_query
from app.queries.netmetrics.recentmetricsquery import get_recent_linegraph, get_recent_metrics_device_info, get_recent_metrics_kpi_query
from config import db_settings
from app.constants.netmetrics.identifiers import RECENT_NET_METRICS_KPI_IDENTIFIER_TYPE

settings = URL.create(
    drivername=db_settings.DRIVERNAME,
    username=db_settings.DATABASE_USERNAME,
    password=db_settings.DATABASE_PASSWORD.get_secret_value(),
    host=db_settings.DATABASE_HOSTNAME,
    database=db_settings.DATABASE_NAME,
    port=db_settings.DATABASE_PORT,
    query={"ssl": db_settings.SSL} if db_settings.SSL else None
)

engine = create_async_engine(settings, echo=True, future=True)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
stack_trace = traceback.format_exc()

Session = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)


async def db_health_check():
    async with Session() as session:
        try:
            result = await session.execute(text("select 1;"))
            if result.scalar() == 1:
                logger.info("Database connection is healthy")
        except Exception as e:
            logger.error(str(e))


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


async def local_authentication(username, password):
    async with Session() as session:
        try:
            query = select(User.password).where(User.username == username)
            result = await session.execute(query)
            hashed_password = result.scalar_one_or_none()
            if hashed_password is None:
                logger.error(f"User not found: {username}\n{stack_trace}")
                raise HTTPException(status_code=404, detail="User not found")
            if not verify_password(password, hashed_password):
                logger.info(f"Authentication Failed")
                raise HTTPException(status_code=403, detail="Not Authenticated")
            return True
        except Exception as e:
            logger.error(f"Database error while getting userdata for username {username}."
                         f"Exception: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=500,
                                detail=f"Database error while getting userdata for username {username}.")


def generate_daily_query(time_zone):
    specified_date = datetime.now(pytz.utc)
    new_timezone = timezone(time_zone)
    specified_date = specified_date.astimezone(new_timezone)
    specified_date = specified_date.replace(hour=0, minute=0, second=0) - timedelta(days=7)
    start_epoch = int(specified_date.timestamp())
    full_query = f"""
                     SELECT 
    TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'YYYY-MM-DD') AS date,
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '00' THEN 1 ELSE 0 END) AS "00",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '01' THEN 1 ELSE 0 END) AS "01",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '02' THEN 1 ELSE 0 END) AS "02",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '03' THEN 1 ELSE 0 END) AS "03",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '04' THEN 1 ELSE 0 END) AS "04",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '05' THEN 1 ELSE 0 END) AS "05",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '06' THEN 1 ELSE 0 END) AS "06",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '07' THEN 1 ELSE 0 END) AS "07",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '08' THEN 1 ELSE 0 END) AS "08",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '09' THEN 1 ELSE 0 END) AS "09",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '10' THEN 1 ELSE 0 END) AS "10",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '11' THEN 1 ELSE 0 END) AS "11",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '12' THEN 1 ELSE 0 END) AS "12",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '13' THEN 1 ELSE 0 END) AS "13",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '14' THEN 1 ELSE 0 END) AS "14",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '15' THEN 1 ELSE 0 END) AS "15",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '16' THEN 1 ELSE 0 END) AS "16",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '17' THEN 1 ELSE 0 END) AS "17",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '18' THEN 1 ELSE 0 END) AS "18",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '19' THEN 1 ELSE 0 END) AS "19",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '20' THEN 1 ELSE 0 END) AS "20",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '21' THEN 1 ELSE 0 END) AS "21",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '22' THEN 1 ELSE 0 END) AS "22",
    SUM(CASE WHEN TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'HH24') = '23' THEN 1 ELSE 0 END) AS "23",
    COUNT(*) AS tests
FROM 
    newresults
where
    to_timestamp(timestamp) AT TIME ZONE '{time_zone}' >= DATE_TRUNC('day',NOW() AT TIME ZONE '{time_zone}') - INTERVAL '7 DAYS'
GROUP BY 
    TO_CHAR(TO_TIMESTAMP("timestamp") AT TIME ZONE '{time_zone}', 'YYYY-MM-DD')
ORDER BY 
    date DESC;
"""
    return text(full_query)


async def get_daily_metrics(time_zone):
    async with Session() as session:

        query = generate_daily_query(time_zone)
        try:

            result = await session.execute(query)
            new_results = result.fetchall()

            columns = result.keys()

            new_results_dicts = [dict(id=index + 1, **dict(zip(columns, row))) for index, row in enumerate(new_results)]

            return new_results_dicts
        except Exception as e:
            logger.error(f"Error while retrieving Daily Metrics: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=500, detail=f"Error while retrieving Daily Metrics: {str(e)}")


def generate_fios_lookup_query(search_key: str, search_value: str, time_zone: str, page: int, page_size: int = 100):
    try:

        column_mapping = {
            "ip_address": TestResults.device_ip_address,
            "serial_number": TestResults.serial_number,
            "circuit_id": TestResults.customer_id
        }

        condition = column_mapping[search_key] == search_value

        offset = (page - 1) * page_size

        total_records_query = select(func.count()).select_from(TestResults).where(condition)

        stmt_query = (select(TestResults.id,
                             TestResults.customer_id,
                             TestResults.serial_number,
                             func.to_char(func.to_timestamp(TestResults.end_time).op("AT TIME ZONE")(time_zone),
                                          'MM/DD/YYYY HH24:MI:SS').label('date'),
                             TestResults.device_ip_address,
                             TestResults.gwr,
                             TestResults.test_type,
                             func.upper(TestResults.client_location).label('device_location'),
                             TestResults.server_location.label('location'),
                             TestResults.speed_tier,
                             TestResults.latency,
                             func.concat_ws(' ', func.to_char(func.coalesce(TestResults.download_test_result, 0),
                                                              'FM9999999999'), 'mbps').label('download_result'),
                             func.concat_ws(' ', func.to_char(func.coalesce(TestResults.upload_test_result, 0),
                                                              'FM9999999999'), 'mbps').label('upload_result'),
                             TestResults.test_protocol,
                             TestResults.firmware_version,
                             TestResults.download_packet_loss,
                             TestResults.upload_packet_loss
                             ).where(condition).order_by(TestResults.end_time.desc()).offset(offset).limit(page_size))

        return total_records_query, stmt_query

    except Exception as e:
        logger.error(f"{e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")


def generate_fwa_history_query(search_key: str, search_value: str, time_zone: str, page: int, page_size: int = 100):
    try:
        column_mapping = {
            "mdn": FWATestResults.mdn
        }

        condition = column_mapping[search_key] == search_value

        offset = (page - 1) * page_size

        total_records_query = select(func.count()).select_from(FWATestResults).where(condition)

        stmt_query = (select(FWATestResults.id,
                             FWATestResults.execution_id,
                             FWATestResults.schedule_id,
                             FWATestResults.test_mode,
                             FWATestResults.mdn,
                             FWATestResults.mac,
                             FWATestResults.client_id,
                             FWATestResults.device_ip_address,
                             func.to_char(
                                 func.to_timestamp(FWATestResults.test_start_time).op("AT TIME ZONE")(time_zone),
                                 'MM/DD/YYYY HH24:MI:SS').label('test_start_time'),
                             func.to_char(
                                 func.to_timestamp(FWATestResults.test_end_time).op("AT TIME ZONE")(time_zone),
                                 'MM/DD/YYYY HH24:MI:SS').label('test_end_time'),
                             FWATestResults.download_test_result,
                             FWATestResults.upload_test_result,
                             FWATestResults.latency,
                             FWATestResults.comments,
                             FWATestResults.imei,
                             FWATestResults.network_type,
                             FWATestResults.gnb,
                             FWATestResults.channel,
                             FWATestResults.device_type,
                             FWATestResults.packet_loss,
                             FWATestResults.jitter,
                             FWATestResults.speedtest_client,
                             FWATestResults.speedtest_server,
                             FWATestResults.session_id,
                             FWATestResults.status
                             ).where(condition).order_by(FWATestResults.id.desc()).offset(offset).limit(page_size))

        return total_records_query, stmt_query

    except Exception as e:
        logger.error(f"{e}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")


async def get_fios_lookup_results(search_key, search_value, page, page_size, time_zone):
    async with Session() as session:

        try:
            total_records_query, stmt_query = generate_fios_lookup_query(search_key=search_key,
                                                                         search_value=search_value, page=page,
                                                                         page_size=page_size,
                                                                         time_zone=time_zone)

            total_records_result = await session.execute(total_records_query)
            total_records = total_records_result.scalar()

            if total_records == 0:
                raise HTTPException(status_code=404, detail=f"No data found for {search_key}: {search_value}")

            result = await session.execute(stmt_query)
            new_results = result.fetchall()

            columns = result.keys()

            headers = {
                "total_results": str(total_records),
                "page": str(page),
                "page_size": str(page_size)
            }

            new_results_dicts = [dict(zip(columns, row)) for row in new_results]

            return new_results_dicts, headers
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            raise HTTPException(status_code=e.status_code, detail=e.detail)


async def add_user(user_name):
    try:
        async with Session() as session:
            result = await session.execute(select(Users).filter(Users.ldap_id == user_name))
            user = result.scalars().first()

            if not user:
                user = Users(ldap_id=user_name,is_test_user=False, acc_type = 'ui')
                session.add(user)
                session.flush()
                
                result = await session.execute(select(Users).filter(Users.ldap_id == user_name))
                user = result.scalars().first()
                
                default_role_result = await session.execute(select(Roles).filter(Roles.role_name == "user"))
                default_role = default_role_result.scalars().first()
                default_team_result = await session.execute(select(Team).filter(Team.team_name == "eview"))
                default_team = default_team_result.scalars().first()
                default_user_result = await session.execute(select(Users).filter(Users.ldap_id == "system"))
                default_user = default_user_result.scalars().first()
                mapping = TeamRoleMap(user_id=user.id, role_id = default_role.id,team_id = default_team.id , updated_by = default_user.id)
                session.add(mapping)
                await session.commit()
                await session.refresh(user)
            else:
                user.last_login = datetime.now()
                await session.commit()
                await session.refresh(user)
                logger.debug(f"User already exists: {user_name}")

    except Exception as e:
        logger.error(f"Error while adding user {user_name}:\n {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=500,
                            detail=f"Error while adding user {user_name}:\n {str(e)}")



async def check_user_is_active(username: str):
    async with Session() as session:

        stmt = select(Users.is_active).where(Users.ldap_id == username)
        result = await session.execute(stmt)
        is_active = result.scalar_one_or_none()

        if is_active is None:
            raise HTTPException(status_code=404, detail="User not found in local DB")
        if not is_active:
            raise HTTPException(status_code=403, detail="User account is inactive")


async def get_distinct_values(column, test_type=None):
    async with Session() as session:
        column_attr = getattr(TestResults, column)
        
        if column == 'network_name':
            # we can not use distinct(column_attr), error: select distinct, orderby expressions must appear in select list
            # So we have to use sub query here to use custom sorting
            sub_query = (
                select(column_attr).distinct().filter(column_attr.is_not(None)).subquery()
            )
            query = select(sub_query.c[column]).order_by(
                case(
                    (sub_query.c[column] == '2G', 1),
                    (sub_query.c[column] == '1G', 2),
                    (sub_query.c[column] == '500M', 3),
                    (sub_query.c[column] == '300M', 4),
                    (sub_query.c[column] == '150M', 5),
                    (sub_query.c[column] == '100M', 6),
                    else_=7
                )
            )
        elif test_type:
            query = select(distinct(column_attr)).where(and_(TestResults.test_type == test_type, column_attr.isnot(None)) ).order_by(column_attr)
            print(query, 'test type', test_type)
        else:
            query = select(distinct(column_attr)).where(column_attr.is_not(None),column_attr.op("~")(r"[A-Za-z]")).order_by(column_attr)

        try:
            result = await session.execute(query)
            results = result.fetchall()

            return [row[0] for row in results]

        except Exception as e:
            logger.error(f"Error while retrieving distinct values for column {column}: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=500,
                                detail=f"Error while retrieving distinct values for column {column}: {str(e)}")


async def fetch_user_filters(user_id):
    async with Session() as session:
        try:
            result = await session.execute(select(User).filter(User.ldap_id == user_id))
            user = result.scalars().first()

            if not user:
                raise HTTPException(status_code=500,
                                    detail=f"No user found with id {user_id} while fetching user filters")
            if not user.filters:
                return None

            return UserFilterResponse(filters=user.filters)

        except Exception as e:
            logger.error(f"Error while fetching user filters for {user_id}: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=500,
                                detail=f"Error while fetching user filters for {user_id}: {str(e)}")


async def add_or_update_user_filters(user_id, filters_request):
    async with Session() as session:
        try:
            result = await session.execute(select(User).filter(User.ldap_id == user_id))
            user = result.scalars().first()

            if not user:
                raise HTTPException(status_code=404,
                                    detail=f"No user found with id {user_id} while adding / updating user filters")

            FILTER_NAMES = ['business_group', 'test_domain', 'test_type', 'remote_data_source', 'device_data_source',
                            'network_name',
                            'client_location', 'server_location']
            user.filters = jsonable_encoder(
                [filter for filter in filters_request.filters if filter.name in FILTER_NAMES])
            await session.commit()
            await session.refresh(user)

            return UserFilterResponse(filters=user.filters)

        except Exception as e:
            logger.error(f"Error while adding user with filters for {user_id}: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=500,
                                detail=f"Error while adding user with filters for {user_id}: {str(e)}")


async def apply_user_filters(stmt, filters: UserFilterResponse):
    data_source_values = set()

    for filter_item in filters.filters:
        if filter_item.name == 'test_domain':
            test_domain = filter_item.values[0]

        if filter_item.name in ['remote_data_source', 'device_data_source']:
            # column = getattr(TestResults, 'data_source')
            data_source_values.update(filter_item.values or [])
        else:
            column = getattr(TestResults, filter_item.name, None)
            if column:
                all_distinct_values = await get_distinct_values(filter_item.name)
                selected_values = set(filter_item.values or [])

                if selected_values and selected_values != set(all_distinct_values):
                    stmt = stmt.filter(column.in_(selected_values))

    if data_source_values:
        stmt = stmt.filter(TestResults.data_source.in_(data_source_values))

    return stmt




async def get_group_by_period(start_time: int, end_time: int, time_zone: str):
    async with Session() as session:
        try:
            period = get_period(start_time, end_time, time_zone)
            if period == 'hour':
                group_by_period = func.date_trunc('hour', func.timezone(time_zone, func.to_timestamp(
                    TestResults.end_time)))  # Timezone is required here EST
            elif period == 'day':
                group_by_period = func.date_trunc('day', func.timezone(time_zone, func.to_timestamp(
                    TestResults.end_time)))
            else:
                group_by_period = func.date_trunc('month', func.timezone(time_zone, func.to_timestamp(
                    TestResults.end_time)))

            return group_by_period
        except Exception as e:
            logger.error(f"Error while fetching the group by period {str(e)} \n {stack_trace}")
            raise HTTPException(status_code=500, detail="Error while fetching the group by period")


async def get_test_results_trend_data(time_zone, start_time, end_time, client_ip, user_id):
    async with (Session() as session):
        group_by_period = await get_group_by_period(start_time, end_time, time_zone)

        stmt = (
            select(
                group_by_period.label('period'),
                TestResults.network_name.label('speed_tier'),
                func.count(TestResults.checksum).label('test_results_count')
            )
            .filter(func.to_timestamp(TestResults.end_time).between(func.to_timestamp(start_time),
                                                                    func.to_timestamp(end_time)))
            .filter(TestResults.network_name.is_not(None))
        )
        # Apply ipaddress filter if provided
        if client_ip:
            stmt = stmt.where(TestResults.client_ip == client_ip)

        user_filters = await fetch_user_filters(user_id)

        if user_filters:
            stmt = await apply_user_filters(stmt, user_filters)
            
        stmt = stmt.group_by(group_by_period, TestResults.network_name).order_by(
            case(
                (TestResults.network_name == '2G', 1),
                (TestResults.network_name == '1G', 2),
                (TestResults.network_name == '500M', 3),
                (TestResults.network_name == '300M', 4),
                (TestResults.network_name == '150M', 5),
                (TestResults.network_name == '100M', 6),
                else_=7
            )).order_by(asc(group_by_period))


        results = await session.execute(stmt)

        test_results_trend_data = results.all()

        if not test_results_trend_data:
            raise HTTPException(status_code=404, detail="No Test results found for the date range")

        return test_results_trend_data

async def get_fwa_history_results(search_key, search_value, page, page_size, time_zone):
    async with Session() as session:

        try:
            total_records_query, stmt_query = generate_fwa_history_query(search_key=search_key,
                                                                         search_value=search_value, page=page,
                                                                         page_size=page_size,
                                                                         time_zone=time_zone)

            total_records_result = await session.execute(total_records_query)
            total_records = total_records_result.scalar()

            if total_records == 0:
                raise HTTPException(status_code=404, detail=f"No data found for {search_key}: {search_value}")

            result = await session.execute(stmt_query)
            new_results = result.fetchall()

            columns = result.keys()

            headers = {
                "total_results": str(total_records),
                "page": str(page),
                "page_size": str(page_size)
            }

            new_results_dicts = [dict(zip(columns, row)) for row in new_results]

            return new_results_dicts, headers
        except Exception as e:
            logger.error(f"{e}\n{traceback.format_exc()}")
            raise HTTPException(status_code=500, detail=f"Database Error: {str(e)}")


def get_status_case():
    return case(
        (TestResults.status_code == 1, 'Invalid parameter name / invalid arguments'),
        (TestResults.status_code == 2, 'Device is not contacting : aborted'),
        (TestResults.status_code == 3, 'Device is not contacting : expiration timeout'),
        (TestResults.status_code == 5, 'Device is not contacting : session timeout'),
        (TestResults.status_code == 6, 'Device is not contacting : connection request failure'),
        (TestResults.status_code == 1911, 'BOM/EOM are set to old results'),
        (TestResults.status_code == 1912, 'Firmware version do not qualify for SPEED TEST'),
        (TestResults.status_code == 1913, 'Due to Busy PON'),
        (TestResults.status_code == 1921, 'SPEED TEST FAILED: Timed out'),
        (TestResults.status_code == 2900, 'BHR Data not found for circuit / Persistent failure in HDM services'),
        (TestResults.status_code == 6508, 'Device was not found (or has been deleted)'),
        else_='Unknown status'
    )


async def build_failed_insights_query(user_id: str, client_ip: str = None, start_time: int = None,
                                      end_time: int = None):
    status_case = get_status_case()
    stmt = select(
        TestResults.status_code,
        status_case.label('status_description'),
        func.count(TestResults.status_code).label('count'),
    ).where(
        TestResults.status_code != 0  # Only include non-zero status codes
    )
    if client_ip:
        stmt = stmt.where(TestResults.client_ip == client_ip)

    if start_time and end_time:
        stmt = stmt.where(TestResults.end_time.between(start_time, end_time))

    # Fetch user filters and apply them to the statement
    user_filters = await fetch_user_filters(user_id)
    if user_filters:
        stmt = await apply_user_filters(stmt, user_filters)

    # Group by status_code for proper aggregation
    stmt = stmt.group_by(TestResults.status_code)
    return stmt


def process_failed_insights(rows):
    failed_insights = []

    for row in rows:
        failed_insights.append({
                "error_code": row.status_code,
                "status_description": row.status_description,
                "value": row.count
                })


    return failed_insights


async def retrieve_failed_insights(user_id: str, client_ip: str = None, start_time: int = None, end_time: int = None):
    async with Session() as session:

        stmt = await build_failed_insights_query(user_id, client_ip, start_time, end_time)

        try:
            # Execute the query and fetch all results
            result = await session.execute(stmt)
            rows = result.fetchall()

            return process_failed_insights(rows)

        except Exception as e:
            logger.error(f"Error while retrieving failed insights: {e} \n {stack_trace}")
            raise HTTPException(status_code=500, detail=f"Error while retrieving failed insights: {str(e)}")


def get_metrics_query(start_time: int, end_time: int):
    stmt = select(
        func.count(TestResults.checksum).label('total_tests'),
        (func.sum(case(((TestResults.performance_status == 'Pass'), 1),
                       else_=0)) * 100.0 / func.count(TestResults.checksum)).label('passed_percentage'),
        (func.sum(case(((TestResults.performance_status == 'Slow'), 1),
                       else_=0)) * 100.0 / func.count(TestResults.checksum)).label('slow_percentage'),
        (func.sum(case(((TestResults.performance_status == 'Fail'), 1),
                       else_=0)) * 100.0 / func.count(TestResults.checksum)).label('failed_percentage')# Failed results where status_code != 0
    ).where(between(TestResults.end_time, start_time, end_time))

    return stmt


def calculate_differences(row_current, row_past):
    if not row_past or row_past.total_tests == 0:
        total_tests_diff = 0
    else:
        total_tests_diff = ((row_current.total_tests - row_past.total_tests) * 100.0) / row_past.total_tests
    pass_diff = (row_current.passed_percentage - row_past.passed_percentage) if row_past.passed_percentage else 0
    slow_diff = (row_current.slow_percentage - row_past.slow_percentage) if row_past.slow_percentage else 0
    fail_diff = (row_current.failed_percentage - row_past.failed_percentage) if row_past.failed_percentage else 0

    return {
        "total_tests_diff": round(total_tests_diff, 2),
        "pass_diff": round(pass_diff, 2),
        "slow_diff": round(slow_diff, 2),
        "fail_diff": round(fail_diff, 2)
    }


def get_readable_time_difference(past_start_time: int, past_end_time: int, time_zone: str) -> str:
    past_start_dt = datetime.fromtimestamp(past_start_time, tz=pytz.timezone(time_zone))
    past_end_dt = datetime.fromtimestamp(past_end_time, tz=pytz.timezone(time_zone))

    comparison_timeframe = f"Compared with {past_start_dt.strftime('%Y-%m-%d %H:%M:%S')} to {past_end_dt.strftime('%Y-%m-%d %H:%M:%S')}"
    return comparison_timeframe


async def get_metrics(user_id: str, client_ip: str = None, start_time: int = None, end_time: int = None,
                      past_start_time: int = None, past_end_time: int = None):
    async with Session() as session:
        # Apply user filters if any
        user_filters = await fetch_user_filters(user_id)

        stmt_current = get_metrics_query(start_time, end_time)

        stmt_past = get_metrics_query(past_start_time, past_end_time)

        if client_ip:
            stmt_current = stmt_current.where(TestResults.client_ip == client_ip)
            stmt_past = stmt_past.where(TestResults.client_ip == client_ip)

        if user_filters:
            stmt_current = await apply_user_filters(stmt_current, user_filters)
            stmt_past = await apply_user_filters(stmt_past, user_filters)

        logger.info(f"CURRENT STMT: {stmt_current}")

        result_current, result_past = await asyncio.gather(session.execute(stmt_current), session.execute(stmt_past))

        row_current = result_current.fetchone()
        row_past = result_past.fetchone()

        if not row_current or row_current.total_tests == 0:
            raise HTTPException(status_code=404, detail="No test results found for the date range")

        differences = calculate_differences(row_current, row_past)

        return row_current, differences



async def delete_user_filters(user_id: str):
    async with Session() as session:
        try:
            stmt = select(User).where(User.username == user_id)
            result = await session.execute(stmt)
            user = result.scalars().first()

            if not user:
                raise HTTPException(status_code=404, detail=f"No user found with id {user_id}")

            if not user.filters:
                raise HTTPException(status_code=400, detail=f"No filters to delete")

            update_stmt = update(User).where(User.username == user_id).values(filters=None)

            await session.execute(update_stmt)

            await session.commit()


        except Exception as e:
            logger.error(f"error while deleting filters for user {user_id}: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=400, detail=f"error while deleting filters for user {user_id}: {str(e)}")


async def recent_net_metrics(identifier_type:str= None,identifier_value: str = None, start_time: int = None, end_time: int = None,user_id: str = None,time_zone: str= None):
    async with Session() as session:
            try:
                identifier_column = getattr(TestResults,RECENT_NET_METRICS_KPI_IDENTIFIER_TYPE[identifier_type.strip().casefold()])
                  
                stmt_kpi = get_recent_metrics_kpi_query(identifier_column,identifier_value)
                logger.info(f"RECENT NET METRICS KPI: {stmt_kpi}")
                
                stmt_device_info = get_recent_metrics_device_info(identifier_column,identifier_value)
                logger.info(f"RECENT NET METRICS DEVICE INFO: {stmt_device_info}")
                

                stmnt_line_graph = get_recent_linegraph(identifier_column,identifier_value,time_zone)
                logger.info(f"CURRENT STMT: {stmnt_line_graph}")
                
                result_kpi, result_device_info, reslt_line_graph = await asyncio.gather(session.execute(stmt_kpi), session.execute(stmt_device_info), session.execute(stmnt_line_graph))
                return result_kpi, result_device_info, reslt_line_graph

            except Exception as e:
                logger.error(f"error while fetching recent net metrics: {str(e)}\n{stack_trace}")
                raise HTTPException(status_code=400, detail=f"error while fetching recent net metrics : {str(e)}")

async def cumulative_net_metrics(identifier_type:str= None,identifier_value: str = None, start_time: int = None, end_time: int = None,user_id: str = None,time_zone: str= None):
    async with Session() as session:
            try:
                identifier_column = getattr(TestResults,RECENT_NET_METRICS_KPI_IDENTIFIER_TYPE[identifier_type.strip().casefold()])
                  
                stmt_kpi = get_cumulative_metrics_kpi_query(identifier_column,identifier_value, start_time, end_time)
                logger.info(f"RECENT NET METRICS KPI: {stmt_kpi}")
                
                stmt_device_info_stmnt1, stmt_device_info_stmnt2, stmt_device_info_stmnt3 = get_cumulative_metrics_device_info(identifier_column,identifier_value, start_time, end_time)
                logger.info(f"RECENT NET METRICS DEVICE INFO: {stmt_device_info_stmnt1, stmt_device_info_stmnt2, stmt_device_info_stmnt3}")
          
                stmnt_line_graph = get_cumulative_graph(identifier_column,identifier_value,start_time, end_time, time_zone)
                logger.info(f"CURRENT STMT: {stmnt_line_graph}")
                
                result_device_info_gwr = await session.execute(stmt_device_info_stmnt1)
                result_device_info_speed_tier = await session.execute(stmt_device_info_stmnt2)
                result_device_info_firmware_version = await session.execute(stmt_device_info_stmnt3)
                result_kpi, reslt_line_graph = await asyncio.gather(session.execute(stmt_kpi), session.execute(stmnt_line_graph))
                return result_kpi, result_device_info_gwr,result_device_info_speed_tier, result_device_info_firmware_version, reslt_line_graph

            except Exception as e:
                logger.error(f"error while fetching cumulative metrics: {str(e)}\n{stack_trace}")
            raise HTTPException(status_code=400, detail=f"error while fetching cumulative metrics : {str(e)}")

 