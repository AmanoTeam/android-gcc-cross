#ifndef _GMON_SYS_SYSCTL_H_
#define _GMON_SYS_SYSCTL_H_

#include <stddef.h>
#include <sys/types.h>

struct clockinfo {
	int hz;
	int tick;
	int profhz;
};

#define CTL_KERN	1
#define KERN_CLOCKRATE	11

int sysctl(const int *, unsigned int, void *, size_t *, const void *, size_t);

#endif
