#include <math.h>

int __fpclassifyf(float) __attribute_const__;

int isnanf(float __x) {
	return __fpclassifyf(__x) == FP_NAN;
}
