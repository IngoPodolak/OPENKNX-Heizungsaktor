#!/bin/sh
# Ablauf-Simulation der Kanallogik auf dem PC (ohne Hardware): ./bauen.sh && ./sim && ./sim_abgleich && ./sim_messwandler && ./sim_kennung
cd "$(dirname "$0")"
S=../../lib/OFM-Heizungsaktor/src
g++ -std=c++17 -O1 -I. -I$S -I../../include -I../../../../common/firmware test.cpp simhw.cpp $S/HeizungsaktorModul.cpp $S/HeizungsaktorKanal.cpp -o sim
g++ -std=c++17 -O1 -I. -I$S -I../../include -I../../../../common/firmware test_abgleich.cpp simhw.cpp $S/HeizungsaktorModul.cpp $S/HeizungsaktorKanal.cpp -o sim_abgleich
g++ -std=c++17 -O1 -I$S test_messwandler.cpp -o sim_messwandler
g++ -std=c++17 -O1 -I. -I$S -I../../include -I../../../../common/firmware test_kennung.cpp simhw.cpp $S/HeizungsaktorModul.cpp $S/HeizungsaktorKanal.cpp -o sim_kennung
