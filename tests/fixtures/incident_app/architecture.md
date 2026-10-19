# Checkout application architecture

This is a deliberately small local development fixture, not a production system.
The client calls checkout /checkout. Checkout calls pricing /quote, then reads
the quote's amount and currency fields. The quote contract is shared by mobile
and web clients in all regions. Pricing owns price calculation; checkout owns
order total assembly. There are no persistent payments or databases in this lab.

The supplied service map declares expected calls. Runtime traces describe actual
requests. Region and client type are synthetic cohorts, not personal profiles.
