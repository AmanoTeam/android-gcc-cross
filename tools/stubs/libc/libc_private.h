#ifndef _GMON_LIBC_PRIVATE_H_
#define _GMON_LIBC_PRIVATE_H_

#include <unistd.h>

#define _write(fd, buf, n)	write((fd), (buf), (n))
#define _open(path, flags, mode)	open((path), (flags), (mode))
#define _close(fd)	close((fd))
#define _warn		warn

const char* _getprogname(void);

int profil(char *, size_t, u_long, u_int);

#endif
