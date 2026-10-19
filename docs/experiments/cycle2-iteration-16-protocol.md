# Cycle 2 iteration 16 protocol

Prospective collection validation, no inference. Preserve iteration14 and15 artifacts.
First test restoration after startup failure and restoration failure using mocked
processes. Add explicit analyzer input selection without changing its default.
Then, with Ollama unloaded, start the isolated benchmark VM and capture one new
baseline/fault/recovery run at cycle2-iteration16-price-barrier-v1 with the existing
30-second trace barrier. No selective retry if it fails. Require all18 price checks,
unchanged DB and flags, exact deployed images, and18/18 frontend/catalog trace joins
in each request's own phase snapshot. Record missingness and barrier delays.
Always attempt baseline restoration and stop VM. This validates collection, not
model accuracy, generalization, independent incident count or human time savings.
