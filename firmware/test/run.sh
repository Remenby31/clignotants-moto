#!/usr/bin/env bash
# Tests du programme sur l'ordinateur : ./firmware/test/run.sh
cd "$(dirname "$0")" && c++ -std=c++17 -I. -O1 -DAMBER_PCT=82 -DPOS_PCT=100 -o host_test host_test.cpp && ./host_test
