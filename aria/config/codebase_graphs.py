"""
ARIA Configuration: Codebase Knowledge Graphs

Maps each API endpoint to its code-level context:
  - Controller class handling the request
  - Service implementation class
  - Feign/HTTP client making downstream calls
  - Downstream service URL
  - Circuit breaker instance name
  - Timeout and CB configuration keys
  - Security/auth configuration class

These graphs enable Layer 3 (RCA) to trace from a telemetry anomaly
back to the specific code and configuration that may be causing it.
"""

# ─────────────────────────────────────────────────────────────────────────────
# Portfolio (Fintech) Codebase Graph
# ─────────────────────────────────────────────────────────────────────────────
CODEBASE_GRAPH_PORTFOLIO = {
    "/portfolio/summary-options": {
        "controller":    "PortfolioSummaryController",
        "service":       "PortfolioSummaryServiceImpl",
        "feign_client":  "PortfolioDataClient.getSummary()",
        "downstream_url":"https://portfolio-data-svc.internal/v1/summary",
        "cb_instance":   "portfolioData",
        "timeout_key":   "resilience4j.timelimiter.instances.portfolioData.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.portfolioData.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "PortfolioDataSecurityConfig",
    },
    "/portfolio/positions": {
        "controller":    "PortfolioPositionsController",
        "service":       "PortfolioPositionsServiceImpl",
        "feign_client":  "PortfolioDataClient.getPositions()",
        "downstream_url":"https://portfolio-data-svc.internal/v1/dashboard/positions",
        "cb_instance":   "portfolioData",
        "timeout_key":   "resilience4j.timelimiter.instances.portfolioData.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.portfolioData.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "PortfolioDataSecurityConfig",
    },
    "/portfolio/balances": {
        "controller":    "AccountBalancesController",
        "service":       "AccountBalancesServiceImpl",
        "feign_client":  "AccountDataClient.getBalances()",
        "downstream_url":"https://account-data-svc.internal/portfolio/balances",
        "cb_instance":   "accountData",
        "timeout_key":   "resilience4j.timelimiter.instances.accountData.timeoutDuration",
        "timeout_val":   "5s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.accountData.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "AccountDataSecurityConfig",
    },
    "/portfolio/performance": {
        "controller":    "PortfolioPerformanceController",
        "service":       "PortfolioPerformanceServiceImpl",
        "feign_client":  "MarketDataClient.getQuoteList()",
        "downstream_url":"https://market-data-svc.internal/v1/quote/list",
        "cb_instance":   "marketData",
        "timeout_key":   "resilience4j.timelimiter.instances.marketData.timeoutDuration",
        "timeout_val":   "4s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.marketData.waitDurationInOpenState",
        "cb_wait_val":   "45s",
        "auth_class":    "MarketDataSecurityConfig",
    },
    "/portfolio/allocations": {
        "controller":    "PortfolioAllocationsController",
        "service":       "PortfolioAllocationsServiceImpl",
        "feign_client":  "PortfolioDataClient.getAllocations()",
        "downstream_url":"https://portfolio-data-svc.internal/v1/dashboard/allocations",
        "cb_instance":   "portfolioData",
        "timeout_key":   "resilience4j.timelimiter.instances.portfolioData.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.portfolioData.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "PortfolioDataSecurityConfig",
    },
    "/monthly-balances": {
        "controller":    "MonthlyBalancesController",
        "service":       "MonthlyBalancesServiceImpl",
        "feign_client":  "AccountDataClient.getMonthlyBalances()",
        "downstream_url":"https://account-data-svc.internal/monthly/balances",
        "cb_instance":   "accountData",
        "timeout_key":   "resilience4j.timelimiter.instances.accountData.timeoutDuration",
        "timeout_val":   "5s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.accountData.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "AccountDataSecurityConfig",
    },
    "/pdfdoc/list": {
        "controller":    "DocumentListController",
        "service":       "DocumentListServiceImpl",
        "feign_client":  "AccountDataClient.listDocuments()",
        "downstream_url":"https://account-data-svc.internal/documents/list",
        "cb_instance":   "accountData",
        "timeout_key":   "resilience4j.timelimiter.instances.accountData.timeoutDuration",
        "timeout_val":   "5s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.accountData.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "AccountDataSecurityConfig",
    },
}

# ─────────────────────────────────────────────────────────────────────────────
# TrainTicket Codebase Graph
# ─────────────────────────────────────────────────────────────────────────────
CODEBASE_GRAPH_TRAINTICKET = {
    "/api/v1/travel/booking": {
        "controller":    "TravelController",
        "service":       "TravelServiceImpl",
        "feign_client":  "OrderClient.createOrder()",
        "downstream_url":"https://ts-order-service.trainticket.k8s.internal/v1/order",
        "cb_instance":   "orderService",
        "timeout_key":   "resilience4j.timelimiter.instances.orderService.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.orderService.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "TravelSecurityConfig",
    },
    "/api/v1/ticket-office/list": {
        "controller":    "TicketOfficeController",
        "service":       "TicketOfficeServiceImpl",
        "feign_client":  "OrderClient.getOrders()",
        "downstream_url":"https://ts-order-service.trainticket.k8s.internal/v1/order/list",
        "cb_instance":   "orderService",
        "timeout_key":   "resilience4j.timelimiter.instances.orderService.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.orderService.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "TicketOfficeSecurityConfig",
    },
    "/api/v1/payment/pay": {
        "controller":    "PaymentController",
        "service":       "PaymentServiceImpl",
        "feign_client":  "PayClient.execute()",
        "downstream_url":"https://ts-payment-service.trainticket.k8s.internal/v1/payment/execute",
        "cb_instance":   "paymentService",
        "timeout_key":   "resilience4j.timelimiter.instances.paymentService.timeoutDuration",
        "timeout_val":   "5s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.paymentService.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "PaymentSecurityConfig",
    },
    "/api/v1/user/profile": {
        "controller":    "UserController",
        "service":       "UserServiceImpl",
        "feign_client":  "UserClient.getProfile()",
        "downstream_url":"https://ts-user-service.trainticket.k8s.internal/v1/users/profile",
        "cb_instance":   "userService",
        "timeout_key":   "resilience4j.timelimiter.instances.userService.timeoutDuration",
        "timeout_val":   "4s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.userService.waitDurationInOpenState",
        "cb_wait_val":   "45s",
        "auth_class":    "UserSecurityConfig",
    },
    "/api/v1/route/query": {
        "controller":    "RouteController",
        "service":       "RouteServiceImpl",
        "feign_client":  "RouteClient.getRoute()",
        "downstream_url":"https://ts-route-service.trainticket.k8s.internal/v1/routes",
        "cb_instance":   "routeService",
        "timeout_key":   "resilience4j.timelimiter.instances.routeService.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.routeService.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "RouteSecurityConfig",
    },
    "/api/v1/contacts/list": {
        "controller":    "ContactsController",
        "service":       "ContactsServiceImpl",
        "feign_client":  "ContactsClient.getContacts()",
        "downstream_url":"https://ts-contacts-service.trainticket.k8s.internal/v1/contacts",
        "cb_instance":   "contactsService",
        "timeout_key":   "resilience4j.timelimiter.instances.contactsService.timeoutDuration",
        "timeout_val":   "3s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.contactsService.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "ContactsSecurityConfig",
    },
    "/api/v1/station/list": {
        "controller":    "StationController",
        "service":       "StationServiceImpl",
        "feign_client":  "StationClient.getStations()",
        "downstream_url":"https://ts-station-service.trainticket.k8s.internal/v1/stations",
        "cb_instance":   "stationService",
        "timeout_key":   "resilience4j.timelimiter.instances.stationService.timeoutDuration",
        "timeout_val":   "2s",
        "cb_wait_key":   "resilience4j.circuitbreaker.instances.stationService.waitDurationInOpenState",
        "cb_wait_val":   "30s",
        "auth_class":    "StationSecurityConfig",
    },
}


def get_codebase_graph(system: str) -> dict:
    """Return the codebase knowledge graph for the given system."""
    if system == "trainticket":
        return dict(CODEBASE_GRAPH_TRAINTICKET)
    return dict(CODEBASE_GRAPH_PORTFOLIO)
