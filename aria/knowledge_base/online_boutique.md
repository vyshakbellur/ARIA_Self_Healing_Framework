# Online Boutique: System Architecture Reference

## Overview
Google's microservices demo (10 services, 5 languages). E-commerce application
with product browsing, cart management, checkout, and payment processing.

## Service Dependency Map

```
frontend (Go) ─────┬──► adservice (Java)         [leaf]
                    ├──► cartservice (C#)          → redis-cart
                    ├──► checkoutservice (Go)      → [cartservice, currencyservice,
                    │                                  emailservice, paymentservice,
                    │                                  productcatalogservice, shippingservice]
                    ├──► currencyservice (Node.js) [leaf]
                    ├──► productcatalogservice (Go) [leaf]
                    ├──► recommendationservice (Py) → productcatalogservice
                    └──► shippingservice (Go)       [leaf]
```

## Service Details

| Service | Type | Language | Downstream | Notes |
|---------|------|----------|------------|-------|
| frontend | Gateway | Go | 7 services | All user traffic enters here. High baseline CPU. |
| checkoutservice | Orchestrator | Go | 6 services | Checkout flow fan-out. If ANY downstream is slow, checkout is slow. |
| cartservice | Mid-tier | C# | redis-cart | Session state. Called by frontend AND checkoutservice. |
| recommendationservice | Mid-tier | Python | productcatalogservice | ML recommendations. CPU-intensive during inference. |
| adservice | Leaf | Java | none | Serves ads. CPU-intensive (JVM). No downstream dependencies. |
| productcatalogservice | Leaf | Go | none | Reads from JSON file. Very fast. |
| currencyservice | Leaf | Node.js | none | Currency conversion. Stateless. |
| emailservice | Leaf | Python | none | Sends confirmation emails. Only called by checkoutservice. |
| paymentservice | Leaf | Node.js | none | Credit card processing. Only called by checkoutservice. |
| shippingservice | Leaf | Go | none | Shipping cost calculation. Called by frontend AND checkoutservice. |

## Cascade Failure Patterns

### If a LEAF service fails (adservice, currencyservice, paymentservice, emailservice, shippingservice, productcatalogservice):
- Only its direct callers show latency increase
- adservice failure: only frontend affected
- paymentservice failure: only checkoutservice affected
- productcatalogservice failure: frontend AND recommendationservice affected
- The faulty service shows the PRIMARY metric anomaly (CPU/MEM/latency spike)

### If a MID-TIER service fails (cartservice, recommendationservice):
- cartservice failure: frontend AND checkoutservice show latency increase
- recommendationservice failure: only frontend affected
- The faulty service shows the PRIMARY metric anomaly
- Its downstream (redis-cart, productcatalogservice) may show SECONDARY effects

### If the GATEWAY fails (frontend):
- All services appear affected because all traffic flows through frontend
- But downstream services show REDUCED traffic, not increased latency
- frontend itself shows the PRIMARY metric anomaly

## Key Diagnostic Rules
1. **CPU fault**: Look for the service with the LARGEST absolute CPU increase
2. **MEM fault**: Look for the service with the LARGEST memory growth
3. **DELAY fault**: Look for the service with the LARGEST latency increase but NO CPU increase
4. **DISK fault**: Look for the service with CPU/latency increase plus memory pressure
5. **LOSS fault**: The root cause service shows latency spike + CPU DROP (less work completing). Look UPSTREAM from the loudest victim — the service whose latency increased the most but CPU decreased is likely the root cause.
