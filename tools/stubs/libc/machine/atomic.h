#ifndef _GMON_MACHINE_ATOMIC_H_
#define _GMON_MACHINE_ATOMIC_H_

#define atomic_cmpset_acq_int(dst, old, new) ({ \
	int _expected = (old); \
	__atomic_compare_exchange_n((dst), &_expected, (new), 0, \
	    __ATOMIC_ACQUIRE, __ATOMIC_RELAXED); \
})

#define atomic_store_rel_int(dst, val) \
	__atomic_store_n((dst), (val), __ATOMIC_RELEASE)

#endif
