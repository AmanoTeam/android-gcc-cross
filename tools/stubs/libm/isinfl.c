#include <math.h>

int __fpclassifyl(long double) __attribute_const__;

int isinfl(long double __x) {
	return __fpclassifyl(__x) == FP_INFINITE;
}
