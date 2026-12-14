#!/bin/sh
# Ablauf-Simulation der Kanallogik auf dem PC (ohne Hardware): ./bauen.sh && ./sim && ./sim_raum && ./sim_abgleich && ./sim_messwandler
cd "$(dirname "$0")"
S=../../lib/OFM-Heizungsaktor/src
g++ -std=c++17 -O1 -I. -I$S -I../../include test.cpp simhw.cpp $S/HeizungsaktorModul.cpp $S/HeizungsaktorKanal.cpp $S/HeizungsaktorRaum.cpp -o sim
g++ -std=c++17 -O1 -I. -I$S -I../../include test_raum.cpp simhw.cpp $S/HeizungsaktorModul.cpp $S/HeizungsaktorKanal.cpp $S/HeizungsaktorRaum.cpp -o sim_raum
g++ -std=c++17 -O1 -I. -I$S -I../../include test_abgleich.cpp simhw.cpp $S/HeizungsaktorModul.cpp $S/HeizungsaktorKanal.cpp $S/HeizungsaktorRaum.cpp -o sim_abgleich
g++ -std=c++17 -O1 -I$S test_messwandler.cpp -o sim_messwandler
