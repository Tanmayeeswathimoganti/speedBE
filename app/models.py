from typing import List, Optional

from pydantic import BaseModel, Field, model_validator
from sqlalchemy import Boolean, Column, Date, DateTime, ForeignKey, Integer, String, Text, Float, func, TIMESTAMP
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class HealthCheck(BaseModel):
    """Response model to validate and return when performing a health check."""
    status: str = "OK"


class LoginRequest(BaseModel):
    username: str
    password: str


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    ldap_id = Column(String, nullable=False)
    is_test_user = Column(Boolean,default=False)
    is_active = Column(Boolean,default=True)
    last_login = Column(DateTime, server_default=func.now(),nullable=True)
    filters = Column(JSONB)
    first_name = Column(String)
    last_name = Column(String)
    email = Column(String, unique=True)
    description = Column(Text)
    created_dt = Column(TIMESTAMP, server_default=func.now())
    updated_dt = Column(TIMESTAMP, server_default=func.now())
    is_online = Column(Boolean, default=False)
    acc_type = Column(String(30))
    password = Column(Text)
    phone = Column(String(50))
    employee_id = Column(String(50))


class NewResultsDaily(BaseModel):
    id: int = Field(serialization_alias="ID")
    date: str = Field(serialization_alias="Date")
    hour_00: int = Field(alias="00")
    hour_01: int = Field(alias="01")
    hour_02: int = Field(alias="02")
    hour_03: int = Field(alias="03")
    hour_04: int = Field(alias="04")
    hour_05: int = Field(alias="05")
    hour_06: int = Field(alias="06")
    hour_07: int = Field(alias="07")
    hour_08: int = Field(alias="08")
    hour_09: int = Field(alias="09")
    hour_10: int = Field(alias="10")
    hour_11: int = Field(alias="11")
    hour_12: int = Field(alias="12")
    hour_13: int = Field(alias="13")
    hour_14: int = Field(alias="14")
    hour_15: int = Field(alias="15")
    hour_16: int = Field(alias="16")
    hour_17: int = Field(alias="17")
    hour_18: int = Field(alias="18")
    hour_19: int = Field(alias="19")
    hour_20: int = Field(alias="20")
    hour_21: int = Field(alias="21")
    hour_22: int = Field(alias="22")
    hour_23: int = Field(alias="23")
    tests: int = Field(serialization_alias="Total Speed Tests")


class IPLookupResults(BaseModel):
    id: int = Field(serialization_alias="id")
    date: str = Field(serialization_alias="Test Date")
    customer_id: Optional[str] = Field(serialization_alias="Circuit ID")
    serial_number: Optional[str] = Field(serialization_alias="Serial Number")
    device_ip_address: Optional[str] = Field(None, serialization_alias="Device IP")
    gwr: Optional[str] = Field("Non-Verizon", serialization_alias="Gateway Router(GWR)")
    firmware_version: Optional[str] = Field(None, serialization_alias="Firmware Version")
    test_type: Optional[str] = Field(None, serialization_alias="Test Type")
    speed_tier: Optional[str] = Field(None, serialization_alias="Speed Tier")
    download_result: Optional[str] = Field(None, serialization_alias="Download Result")
    upload_result: Optional[str] = Field(None, serialization_alias="Upload Result")
    device_location: Optional[str] = Field(None, serialization_alias="Device Location")
    location: Optional[str] = Field(None, serialization_alias="Server Location")
    test_protocol: Optional[str] = Field(None, serialization_alias="Test Protocol")
    latency: Optional[float] = Field(None, serialization_alias="Latency")
    download_packet_loss: Optional[float] = Field(None, serialization_alias="Download Packet Loss")
    upload_packet_loss: Optional[float] = Field(None, serialization_alias="Upload Packet Loss")

    @model_validator(mode="before")
    def set_default_values(cls, values):
        if values.get("gwr") is None:
            values["gwr"] = "Non-Verizon"
        return values


class IPLookupResults_Local(BaseModel):
    date: str
    customer_id: str = Field(serialization_alias="Circuit ID")
    serial_number: str = Field(serialization_alias="Serial Number")
    device_ip_address: Optional[str] = Field(None, serialization_alias="Device IP")
    test_type: Optional[str] = Field(None, serialization_alias="TestType")
    device_location: Optional[str] = Field(None, serialization_alias="Device Location")
    location: Optional[str] = Field(None, serialization_alias="Server Location")
    speed_tier: Optional[str] = Field(None, serialization_alias="Speed Tier")
    latency: Optional[float] = Field(None, serialization_alias="Latency")
    download_result: Optional[str] = Field(None, serialization_alias="Download Result")
    upload_result: Optional[str] = Field(None, serialization_alias="Upload Result")


class FwaLookupResults(BaseModel):
    id: int
    execution_id: str = Field(serialization_alias="executionId")
    schedule_id: int = Field(serialization_alias="scheduleId")
    test_mode: str = Field(serialization_alias="testMode")
    mdn: str
    mac: str
    client_id: str = Field(serialization_alias="clientId")
    device_ip_address: str = Field(serialization_alias="ipAddress")
    test_start_time: str = Field(serialization_alias="testStartTime")
    test_end_time: str = Field(serialization_alias="testStopTime")
    download_test_result: float = Field(serialization_alias="downloadResult")
    upload_test_result: float = Field(serialization_alias="uploadResult")
    latency: float
    comments: str
    imei: str
    network_type: str = Field(serialization_alias="networkType")
    gnb: str
    channel: str
    device_type: str = Field(serialization_alias="deviceType")
    packet_loss: float = Field(serialization_alias="packetloss")
    jitter: float
    speedtest_client: str = Field(serialization_alias="speedtestclient")
    speedtest_server: int = Field(serialization_alias="speedtestserver")
    session_id: str = Field(serialization_alias="sessionId")
    status: str

class FWATestResults(Base):
    __tablename__ = 'fwa_testresults'

    id = Column(Integer, primary_key=True)
    execution_id = Column(String(50))
    schedule_id = Column(Integer)
    test_mode = Column(String(50))
    mdn = Column(String(50))
    mac = Column(String(50))
    client_id = Column(String(50))
    device_ip_address = Column(String(50))
    test_start_time = Column(Integer)
    test_end_time = Column(Integer)
    download_test_result = Column(Float)
    upload_test_result = Column(Float)
    latency = Column(Float)
    comments = Column(String(50))
    imei = Column(String(50))
    network_type = Column(String(50))
    gnb = Column(String(50))
    channel = Column(String(50))
    device_type = Column(String(50))
    packet_loss = Column(Float)  # = Field(serialization_alias="packetloss")
    jitter = Column(Float)
    speedtest_client = Column(String(50))  # = Field(serialization_alias="speedtestclient")
    speedtest_server = Column(Integer)  # = Field(serialization_alias="speedtestserver")
    session_id = Column(String(50))
    status = Column(String(50))

class UserFilterItem(BaseModel):
    name: str
    values: List[str]


class UserFilterRequest(BaseModel):
    filters: List[UserFilterItem]


class UserFilterResponse(BaseModel):
    filters: Optional[List[UserFilterItem]] = []


class UploadSpeedData(BaseModel):
    speed_tier: str
    dates: List[str]
    avg_speeds: List[int]


class DownloadSpeedData(BaseModel):
    speed_tier: str
    dates: List[str]
    avg_speeds: List[int]


class AvgSpeedResponse(BaseModel):
    download: List[DownloadSpeedData]
    upload: List[UploadSpeedData]


class TestResultsTrendData(BaseModel):
    speed_tier: str
    period: List[str]
    test_results_count: List[int]


class TestResultsTrendResponse(BaseModel):
    data: List[TestResultsTrendData]


class TestResults(Base):
    __tablename__ = 'testresults'

    id = Column(Integer, primary_key=True, index=True)
    test_date =Column(Date),
    customer_id = Column(String(50))
    serial_number = Column(String(50))
    gwr = Column(String(50))
    device_ip_address = Column(String(50), index=True)
    test_type = Column(String(50))
    speed_tier = Column(String(20), index=True)
    start_time = Column(Integer, index=True)
    end_time = Column(Integer, index=True)
    download_speed = Column(Integer)
    upload_speed = Column(Integer)
    latency = Column(Integer)
    download_test_result = Column(Integer, index=True)
    upload_test_result = Column(Integer, index=True)
    business_group = Column(String(20), index=True)
    test_domain = Column(String(20), index=True)
    data_source = Column(String(20), index=True)
    client_location = Column(String(20), index=True)
    server_location = Column(String(20), index=True)
    status_code = Column(Integer, index=True)
    checksum = Column(String(50), index=True)
    network_name = Column(String(20), index=True)
    test_type = Column(String(20), index=True)
    test_protocol = Column(String(50))
    firmware_version = Column(String(50))
    test_result_status = Column(String(50), index=True)
    download_packet_loss = Column(Float)
    upload_packet_loss = Column(Float)
    router_model = Column(String(50))
    system_name = Column(String(50))
    olt_model = Column(String(50))
    gwr_state = Column(String(50))
    performance_status = Column(String(50), index=True)


class TestStatisticsResponse(BaseModel):
    total_tests: int
    executed_percentage: float
    passed_percentage: float
    slow_percentage: float
    failed_percentage: float


class StatusDetail(BaseModel):
    description: str
    value: float


class Differences(BaseModel):
    total_tests_percentage: float
    pass_percentage: float
    slow_percentage: float
    fail_percentage: float


class PastMetrics(BaseModel):
    duration: str
    differences: Differences


class CurrentMetrics(BaseModel):
    total_tests: int
    pass_percentage: float
    slow_percentage: float
    failed_percentage: float


class DataObject(BaseModel):
    current: CurrentMetrics
    past: PastMetrics


class MetricsResponse(BaseModel):
    data: List[DataObject]
   