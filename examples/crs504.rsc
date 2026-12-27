# CRS504 isolated test only. No existing bridge or data port configuration.
# All data cables disconnected. Leave management on a separate interface.
# Use RouterOS v7.12 or newer with 25G-baseCR. Apply once only.
/interface ethernet
set qsfp28-1-1 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-1-2 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-1-3 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-1-4 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-2-1 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-2-2 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-2-3 advertise=25G-baseCR auto-negotiation=yes
set qsfp28-2-4 advertise=25G-baseCR auto-negotiation=yes
/interface bridge
add name=lab25 vlan-filtering=yes frame-types=admit-only-vlan-tagged ingress-filtering=yes
/interface bridge port
add bridge=lab25 interface=qsfp28-1-1 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-1-2 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-1-3 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-1-4 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-2-1 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-2-2 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-2-3 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
add bridge=lab25 interface=qsfp28-2-4 hw=yes pvid=110 ingress-filtering=yes frame-types=admit-only-untagged-and-priority-tagged
/interface bridge vlan
add bridge=lab25 vlan-ids=110 untagged=qsfp28-1-1,qsfp28-1-2,qsfp28-1-3,qsfp28-1-4,qsfp28-2-1,qsfp28-2-2,qsfp28-2-3,qsfp28-2-4
/interface bridge port print
/interface bridge vlan print
