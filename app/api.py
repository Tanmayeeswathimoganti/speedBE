import asyncio
import traceback
from typing import List
from typing import Optional

from fastapi import APIRouter, HTTPException, Header, Query, status, Request
from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse
from starlette.responses import Response

from app.auth.jwt_auth import create_access_token
from app.auth.ldap_auth import authenticate
from app.database import (cumulative_net_metrics, logger, get_daily_metrics, get_fios_lookup_results, local_authentication,
                          get_distinct_values, fetch_user_filters, add_or_update_user_filters, add_user,
                          get_test_results_trend_data, get_readable_time_difference, get_metrics, recent_net_metrics,
                          retrieve_failed_insights, delete_user_filters, get_fwa_history_results, check_user_is_active)
from app.dependencies import (construct_response_cumulative_net_metrics, construct_response_recent_net_metrics, construct_response_test_results_trend, check_authorization,
                              construct_response_test_metrics, get_default_start_end_time,
                              get_yesterday_start_end_time, get_previous_start_and_end_time,
                              get_default_start_end_time_with_timezone, get_past_start_and_end_time_with_timezone)
from app.logging.local_logging import stack_trace
from app.models import (HealthCheck, LoginRequest, NewResultsDaily, IPLookupResults, IPLookupResults_Local,
                        UserFilterResponse, UserFilterRequest, TestResultsTrendResponse, MetricsResponse,
                        FwaLookupResults)
from app.services.usermanagement import check_role
from config import config

router = APIRouter(prefix='/eview2-ws/api/v1')


@router.get(
    "/healthz",
    tags=["healthcheck"],
    summary="Perform a Health Check",
    status_code=status.HTTP_200_OK,
    response_model=HealthCheck,
)
def get_health() -> HealthCheck:
    return HealthCheck(status="OK")


@router.post("/authenticate")
async def login(login_request: LoginRequest, account_type: str = Query("ad")):
    try:
        if account_type.lower() == "local":
            is_auth = await local_authentication(login_request.username, login_request.password)
        elif account_type.lower() == "ad":
            is_auth = authenticate(login_request.username, login_request.password)

            if is_auth:
                await add_user(login_request.username)

                await check_user_is_active(login_request.username)
        else:
            logger.error(f"Invalid Account Type Parameter\n{stack_trace}")
            raise HTTPException(status_code=400, detail="Invalid Account Type")

        if is_auth:
            role = await check_role(login_request.username)
            access_token = create_access_token(data={"sub": login_request.username,"role":role})
            return {"access_token": access_token, "token_type": "bearer", "expiry": config.ACCESS_TOKEN_EXPIRE_MINUTES}
        else:
            logger.error(f"Authentication Failed\n{stack_trace}")
            raise HTTPException(status_code=401, detail="Invalid credentials")
    except HTTPException as e:
        logger.error(f"{e}\n{stack_trace}")
        raise e
    except Exception as e:
        logger.error(f"Unexpected error occurred: {str(e)}\n{stack_trace}")
        raise HTTPException(status_code=500, detail=f"Unexpected error occurred, Internal Server Error {str(e)}")


@router.get("/ip_lookup", response_model=list[IPLookupResults])
async def get_fios_lookup(request: Request,
                          authorization: str = Header(None),
                          page: int = Query(1, ge=0),
                          page_size: int = Query(100, le=1500),
                          time_zone: str = Query('America/New_York')
                          ):
    current_user = await check_authorization(authorization)

    query_params = dict(request.query_params)

    ALLOWED_KEYS = {"ip_address", "serial_number", "circuit_id"}
    search_criteria = {key: value for key, value in query_params.items() if key in ALLOWED_KEYS and value}

    invalid_params = [key for key in query_params.keys() if
                      key not in ALLOWED_KEYS and key not in {"page", "page_size", "time_zone"}]

    if invalid_params:
        raise HTTPException(status_code=400, detail=f"invalid query parameters")

    if len(search_criteria) > 1:
        raise HTTPException(status_code=400, detail="Only one search criteria can be provided at a time")

    if not search_criteria:
        raise HTTPException(status_code=400, detail="At least one search criteria must be provided")

    if page == 0:
        raise HTTPException(status_code=400, detail=f"Invalid page number")

    search_key, search_value = next(iter(search_criteria.items()))

    results, headers = await get_fios_lookup_results(search_key=search_key, search_value=search_value,
                                                     page=page, page_size=page_size,
                                                     time_zone=time_zone)
    if not results:
        return []
    if current_user == "eview-lookup":
        results = [IPLookupResults_Local(**res) for res in results]
    else:
        results = [IPLookupResults(**res) for res in results]

    # Ensure to include additional headers from `headers`
    response_headers = dict(headers)
    return JSONResponse(
        content=(jsonable_encoder(results)),
        headers=response_headers
    )
    # Ensure to include additional headers from `headers`
    response_headers = dict(headers)
    return JSONResponse(
        content=(jsonable_encoder(results)),
        headers=response_headers
    )

@router.get("/filters")
async def filters(authorization: str = Header(None)):
    try:
        if await check_authorization(authorization):
            business_group_task = get_distinct_values("business_group")
            test_domain_task = get_distinct_values("test_domain")
            remote_data_source_task = get_distinct_values("data_source", "Remote")
            device_data_source_task = get_distinct_values("data_source", "Device")
            network_name_task = get_distinct_values("network_name")
            client_location_task = get_distinct_values("client_location")
            server_location_task = get_distinct_values("server_location")

            business_groups, test_domains, remote_data_sources, device_data_sources, network_names, client_locations, server_locations = await asyncio.gather(
                business_group_task,
                test_domain_task,
                remote_data_source_task,
                device_data_source_task,
                network_name_task,
                client_location_task,
                server_location_task
            )

            DEFAULT_FILTERS = [
                {
                    "name": "business_group",
                    "values": business_groups,
                    "displayName": "Business Group"
                },
                {
                    "name": "test_domain",
                    "values": test_domains,
                    "displayName": "Test Domain"
                },
                {
                    "name": "test_type",
                    "displayName": "Test Type",
                    "values": [
                        {
                            "name": "remote_data_source",
                            "values": remote_data_sources,
                            "displayName": "Remote"
                        },
                        {
                            "name": "device_data_source",
                            "values": device_data_sources,
                            "displayName": "Device"
                        }
                    ]
                },
                {
                    "name": "network_name",
                    "values": network_names,
                    "displayName": "Speed Tier"
                },
                {
                    "name": "client_location",
                    "values": client_locations,
                    "displayName": "Device Location"
                },
                {
                    "name": "server_location",
                    "values": server_locations,
                    "displayName": "Server Location"
                }
            ]

            return DEFAULT_FILTERS

    except Exception as e:
        logger.error(f"Error while retrieving the default filters:\n{str(e)}\n{traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Error while retrieving the default filters: {str(e)}")


@router.put("/filters/fios", response_model=UserFilterResponse)
async def update_user_filters(filters: UserFilterRequest, authorization: str = Header(None), user_id: str = None):
    try:
        user_id = await check_authorization(authorization)
        if user_id:
            user_filters = await add_or_update_user_filters(user_id, filters)

            return user_filters

    except Exception as e:
        logger.error(f"Error while adding / updating the user filters for {user_id}:\n{str(e)}\n{stack_trace}")
        raise HTTPException(status_code=500,
                            detail=f"Error while adding / updating the user filters for {user_id}: {str(e)}")


@router.get("/filters/fios", response_model=UserFilterResponse)
async def get_user_filters(authorization: str = Header(None), user_id: str = None):
    try:
        user_id = await check_authorization(authorization)
        if user_id:
            user_filters = await fetch_user_filters(user_id)

            if not user_filters:
                return UserFilterResponse(filters=[])

            return user_filters

    except Exception as e:
        logger.error(f"Error while retrieving the user filters for {user_id}:\n{str(e)}\n{stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)


@router.get("/test_results_trend", response_model=TestResultsTrendResponse)
async def get_test_results_trend(
        authorization: str = Header(None),
        client_ip: Optional[str] = None,
        start_time: Optional[int] = Query(None, description="Start time in epoch"),
        end_time: Optional[int] = Query(None, description="End time in epoch"),
        time_zone: Optional[str] = Query("America/New_York")
):
    try:
        user_id = await check_authorization(authorization)
        if user_id:
            if not start_time and not end_time:
                start_time, end_time = get_default_start_end_time_with_timezone(time_zone)

            results = await get_test_results_trend_data(time_zone, start_time, end_time, client_ip, user_id)

            response = construct_response_test_results_trend(start_time, end_time, time_zone, results)

            return response
    except Exception as e:
        logger.error(f"Error: {str(e)} \n {traceback.format_exc()}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)


@router.get("/failed_insights", response_model=List[dict])
async def failed_insights(
        client_ip: Optional[str] = Query(None, description="Client IP"),
        start_time: Optional[int] = Query(None, description="Start timestamp"),
        end_time: Optional[int] = Query(None, description="End timestamp"),
        authorization: str = Header(None)
):
    try:
        user_id = await check_authorization(authorization)
        if user_id:
            if not start_time and not end_time:
                start_time, end_time = get_default_start_end_time()
            if (start_time and not end_time) or (end_time and not start_time):
                raise HTTPException(status_code=400,
                                    detail="Both start_time and end_time must be provided for custom time range")
            # Pass the query parameters to the database function
            insights = await retrieve_failed_insights(user_id, client_ip, start_time, end_time)
            return insights
    except Exception as e:
        logger.error(f"Error while retrieving failed insights: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)


@router.get("/get_metrics", response_model=MetricsResponse)
async def metrics(
        client_ip: Optional[str] = Query(None, description="Client IP"),
        start_time: Optional[int] = Query(None, description="Start time in epoch (default: start of current day)"),
        end_time: Optional[int] = Query(None, description="End time in epoch (default: current time)"),
        authorization: str = Header(None),
        timezone: Optional[str] = Query("America/New_York")
):
    try:
        user_id = await check_authorization(authorization)
        if user_id:
            past_start_time, past_end_time = get_past_start_and_end_time_with_timezone(start_time, end_time, timezone)

            # Fetch the metrics and differences with the appropriate time ranges
            current_metrics, differences = await get_metrics(
                user_id=user_id,
                client_ip=client_ip,
                start_time=start_time,
                end_time=end_time,
                past_start_time=past_start_time,
                past_end_time=past_end_time
            )

            time_diff = get_readable_time_difference(past_start_time, past_end_time, timezone)

            response = construct_response_test_metrics(current_metrics=current_metrics,
                                                       time_diff=time_diff, differences=differences)

            return response
    except Exception as e:
        logger.error(f"Error while retrieving metrics: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=e.status_code, detail=e.detail)


@router.delete("/filters/fios", status_code=204)
async def delete_user_filter(authorization: str = Header(None), user_id: str = None):
    user_id = await check_authorization(authorization)
    if user_id:
        await delete_user_filters(user_id)
        return Response(status_code=204)

@router.get("/net_metrics")
async def net_metrics(
        identifier_type: Optional[str] = Query(None, description="User Input might be (IPv4 Address/Serial Number/Circuit Id)"),
        identifier_value: Optional[str] = Query(None, description="Search Input by User"),
        start_time: Optional[int] = Query(None, description="Start timestamp"),
        end_time: Optional[int] = Query(None, description="End timestamp"),
        authorization: str = Header(None),
        timezone: Optional[str] = Query("America/New_York")
):
    try:
        user_id = await check_authorization(authorization)
        response = None
        if user_id:

            result_kpi, result_device_info, reslt_line_graph = await recent_net_metrics(identifier_type,identifier_value,start_time,end_time,user_id,timezone)
            response = construct_response_recent_net_metrics(result_kpi, result_device_info, reslt_line_graph)
        return response
    except HTTPException as e:
        raise e
    except Exception as e:
        logger.error(f"Error while retrieving net metrics: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="internal server error")
        

@router.get("/net_metrics/cumulative")
async def net_metrics(
        identifier_type: Optional[str] = Query(None, description="User Input might be (IPv4 Address/Serial Number/Circuit Id)"),
        identifier_value: Optional[str] = Query(None, description="Search Input by User"),
        start_time: Optional[int] = Query(None, description="Start timestamp"),
        end_time: Optional[int] = Query(None, description="End timestamp"),
        timezone: Optional[str] = Query("America/New_York"),
        authorization: str = Header(None)
      
):
    try:
        user_id = await check_authorization(authorization)
        if user_id:

            result_kpi, result_device_info_gwr,result_device_info_speed_tier, result_device_info_firmware_version, reslt_line_graph = await cumulative_net_metrics(identifier_type,identifier_value,start_time,end_time,user_id,timezone)
            response = construct_response_cumulative_net_metrics(result_kpi, result_device_info_gwr,result_device_info_speed_tier, result_device_info_firmware_version, reslt_line_graph)
        return response
    except Exception as e:
        logger.error(f"Error while retrieving cumulative net metrics: {str(e)} \n {stack_trace}")
        raise HTTPException(status_code=500, detail="internal server error")