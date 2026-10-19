# Cycle 2 iteration 8 protocol

Schema-order-only comparison: alphabetized claim fields versus insertion-ordered
claim fields (four observations/compliance claims before origin). Identical neutral
prompt, claim schema semantics, frozen iteration05 packets and gemma3:4b/options.
Change only properties order in serialized format schema; retain other key orders.
Persist exact wire bytes as text and returned JSON field order. Do not assert causal
reasoning order merely from schema order. Two smoke then a alphabetical, a ordered,
b ordered, b alphabetical: six calls maximum, 60s/call, 300s/batch, no retries.
Score origin/claim truth/self-consistency after freeze with existing fixture scorer.
Test wire semantic equality and actual property sequence before inference. This is
the last narrow formatting diagnostic before a separate model-size or harness audit;
do not consume the cycle endlessly tuning two development examples.
