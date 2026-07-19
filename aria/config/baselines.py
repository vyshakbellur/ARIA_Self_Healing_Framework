"""
ARIA Configuration: Baseline Telemetry Snapshots

Known-good telemetry snapshots for each target system.
These represent normal operating conditions against which
anomalies are detected (Layer 2).

ARIA Telemetry Format:
    Each baseline is a dict keyed by API endpoint path.
    Per endpoint:
        method           : HTTP method (GET/POST)
        downstream       : Name of the downstream service called
        statuses         : Dict of HTTP status code → fraction (e.g., {"200": 0.993})
        avg_time_ms      : Average response latency in milliseconds
        avg_time_stddev  : Standard deviation of response latency
        tpm              : Transactions per minute
        tpm_stddev       : Standard deviation of TPM
        slow_ratio_3s    : Fraction of requests exceeding 3-second SLA
        response_size_bytes : Average response body size in bytes
"""

# ─────────────────────────────────────────────────────────────────────────────
# Portfolio Service (Fintech demo system)
# ─────────────────────────────────────────────────────────────────────────────
BASELINE_PORTFOLIO = {
    "/portfolio/summary-options": {
        "method": "GET",
        "downstream": "portfolioData",
        "statuses": {"200": 0.993, "400": 0.005, "500": 0.002},
        "avg_time_ms": 220,
        "avg_time_stddev": 45,
        "tpm": 95,
        "tpm_stddev": 12,
        "slow_ratio_3s": 0.01,
        "response_size_bytes": 4800,
    },
    "/portfolio/positions": {
        "method": "GET",
        "downstream": "portfolioData",
        "statuses": {"200": 0.996, "400": 0.003, "500": 0.001},
        "avg_time_ms": 340,
        "avg_time_stddev": 60,
        "tpm": 110,
        "tpm_stddev": 15,
        "slow_ratio_3s": 0.02,
        "response_size_bytes": 12000,
    },
    "/portfolio/balances": {
        "method": "GET",
        "downstream": "accountData",
        "statuses": {"200": 0.997, "400": 0.002, "500": 0.001},
        "avg_time_ms": 180,
        "avg_time_stddev": 30,
        "tpm": 130,
        "tpm_stddev": 18,
        "slow_ratio_3s": 0.005,
        "response_size_bytes": 2400,
    },
    "/portfolio/performance": {
        "method": "GET",
        "downstream": "marketData",
        "statuses": {"200": 0.994, "400": 0.004, "500": 0.002},
        "avg_time_ms": 450,
        "avg_time_stddev": 90,
        "tpm": 75,
        "tpm_stddev": 10,
        "slow_ratio_3s": 0.03,
        "response_size_bytes": 8600,
    },
    "/portfolio/allocations": {
        "method": "GET",
        "downstream": "portfolioData",
        "statuses": {"200": 0.995, "400": 0.004, "500": 0.001},
        "avg_time_ms": 160,
        "avg_time_stddev": 25,
        "tpm": 88,
        "tpm_stddev": 10,
        "slow_ratio_3s": 0.008,
        "response_size_bytes": 3200,
    },
    "/monthly-balances": {
        "method": "GET",
        "downstream": "accountData",
        "statuses": {"200": 0.990, "400": 0.007, "500": 0.003},
        "avg_time_ms": 290,
        "avg_time_stddev": 55,
        "tpm": 60,
        "tpm_stddev": 8,
        "slow_ratio_3s": 0.02,
        "response_size_bytes": 5100,
    },
    "/pdfdoc/list": {
        "method": "GET",
        "downstream": "accountData",
        "statuses": {"200": 0.992, "400": 0.006, "500": 0.002},
        "avg_time_ms": 210,
        "avg_time_stddev": 40,
        "tpm": 45,
        "tpm_stddev": 6,
        "slow_ratio_3s": 0.01,
        "response_size_bytes": 1800,
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# TrainTicket Benchmark (Academic microservice benchmark — 40+ services)
# ─────────────────────────────────────────────────────────────────────────────
BASELINE_TRAINTICKET = {
    "/api/v1/travel/booking": {
        "method": "POST",
        "downstream": "orderService",
        "statuses": {"200": 0.992, "400": 0.005, "500": 0.003},
        "avg_time_ms": 280,
        "avg_time_stddev": 50,
        "tpm": 120,
        "tpm_stddev": 15,
        "slow_ratio_3s": 0.015,
        "response_size_bytes": 1200,
    },
    "/api/v1/ticket-office/list": {
        "method": "GET",
        "downstream": "orderService",
        "statuses": {"200": 0.995, "400": 0.003, "500": 0.002},
        "avg_time_ms": 150,
        "avg_time_stddev": 30,
        "tpm": 85,
        "tpm_stddev": 10,
        "slow_ratio_3s": 0.008,
        "response_size_bytes": 8500,
    },
    "/api/v1/payment/pay": {
        "method": "POST",
        "downstream": "paymentService",
        "statuses": {"200": 0.996, "400": 0.003, "500": 0.001},
        "avg_time_ms": 320,
        "avg_time_stddev": 60,
        "tpm": 110,
        "tpm_stddev": 12,
        "slow_ratio_3s": 0.02,
        "response_size_bytes": 900,
    },
    "/api/v1/user/profile": {
        "method": "GET",
        "downstream": "userService",
        "statuses": {"200": 0.994, "400": 0.004, "500": 0.002},
        "avg_time_ms": 190,
        "avg_time_stddev": 40,
        "tpm": 95,
        "tpm_stddev": 12,
        "slow_ratio_3s": 0.01,
        "response_size_bytes": 3100,
    },
    "/api/v1/route/query": {
        "method": "GET",
        "downstream": "routeService",
        "statuses": {"200": 0.993, "400": 0.005, "500": 0.002},
        "avg_time_ms": 210,
        "avg_time_stddev": 45,
        "tpm": 140,
        "tpm_stddev": 20,
        "slow_ratio_3s": 0.012,
        "response_size_bytes": 4600,
    },
    "/api/v1/contacts/list": {
        "method": "GET",
        "downstream": "contactsService",
        "statuses": {"200": 0.991, "400": 0.006, "500": 0.003},
        "avg_time_ms": 170,
        "avg_time_stddev": 35,
        "tpm": 55,
        "tpm_stddev": 8,
        "slow_ratio_3s": 0.007,
        "response_size_bytes": 2800,
    },
    "/api/v1/station/list": {
        "method": "GET",
        "downstream": "stationService",
        "statuses": {"200": 0.997, "400": 0.002, "500": 0.001},
        "avg_time_ms": 120,
        "avg_time_stddev": 20,
        "tpm": 200,
        "tpm_stddev": 25,
        "slow_ratio_3s": 0.003,
        "response_size_bytes": 12400,
    },
}


def get_baseline(system: str) -> dict:
    """Return the baseline telemetry for the given system."""
    if system == "trainticket":
        return dict(BASELINE_TRAINTICKET)
    return dict(BASELINE_PORTFOLIO)
