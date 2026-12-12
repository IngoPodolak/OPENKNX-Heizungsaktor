#pragma once
#include <stdint.h>
#include <stdlib.h>
#include <stdio.h>
#include <string>
#include <algorithm>
#include <cmath>
#include <ctype.h>
#include <string.h>
#include <math.h>
using std::min; using std::max;
extern uint32_t simMillis;
inline uint32_t millis() { return simMillis; }
#define constrain(x,a,b) ((x)<(a)?(a):((x)>(b)?(b):(x)))
