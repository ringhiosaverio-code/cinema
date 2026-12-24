#!/bin/sh
# compila il nucleo di Inchiostro (serve un processore con AVX-512)
cd "$(dirname "$0")" && g++ -O3 -march=native -ffast-math -fno-finite-math-only -fPIC -shared -std=c++17 -w ink.cpp cloth.cpp -o ink.so && ls -l ink.so
