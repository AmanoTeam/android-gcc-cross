#include <sys/gmon.h>

#include <elf.h>
#include <errno.h>
#include <signal.h>
#include <stdint.h>
#include <string.h>
#include <sys/sysctl.h>
#include <sys/time.h>
#include <sys/ucontext.h>
#include <unistd.h>

int _gmon_profrate;

extern char __ehdr_start[];

uintptr_t
_gmon_load_bias(void)
{
#if UINTPTR_MAX > 0xffffffffUL
	const Elf64_Ehdr *ehdr = (const void *)__ehdr_start;
#else
	const Elf32_Ehdr *ehdr = (const void *)__ehdr_start;
#endif

	if (ehdr->e_ident[EI_MAG0] == ELFMAG0 && ehdr->e_type == ET_DYN)
		return (uintptr_t)ehdr;
	return 0;
}

static u_short *volatile p_samples;
static volatile size_t p_nsamples;
static volatile u_long p_offset;
static volatile u_int p_scale;
static int p_enabled;
static struct sigaction p_old_action;
static struct itimerval p_old_timer;

static u_long
profil_pc(void *ctx)
{
	ucontext_t *uc = (ucontext_t *)ctx;

#if defined(__x86_64__)
	return (uintptr_t)uc->uc_mcontext.gregs[REG_RIP];
#elif defined(__i386__)
	return (uintptr_t)uc->uc_mcontext.gregs[REG_EIP];
#elif defined(__aarch64__)
	return (uintptr_t)uc->uc_mcontext.pc;
#elif defined(__arm__)
	return (uintptr_t)uc->uc_mcontext.arm_pc;
#elif defined(__riscv)
	return (uintptr_t)uc->uc_mcontext.__gregs[0];
#else
	(void)uc;
	return 0;
#endif
}

static void
profil_counter(int signr, siginfo_t *info, void *ctx)
{
	u_long pc;
	size_t i;

	(void)signr;
	(void)info;

	if (p_samples == NULL)
		return;

	pc = profil_pc(ctx);
	if (pc < p_offset)
		return;

	i = (pc - p_offset) / 2;
	i = i / 65536 * p_scale + i % 65536 * p_scale / 65536;
	if (i < p_nsamples)
		p_samples[i]++;
}

static int
profil_disable(void)
{
	if (!p_enabled)
		return 0;
	p_enabled = 0;
	p_samples = NULL;
	if (setitimer(ITIMER_PROF, &p_old_timer, NULL) < 0)
		return -1;
	if (sigaction(SIGPROF, &p_old_action, NULL) < 0)
		return -1;
	return 0;
}

int
profil(char *samples, size_t size, u_long offset, u_int scale)
{
	struct sigaction act;
	struct itimerval timer;
	long hz;
	long usec;

	if (samples == NULL)
		return profil_disable();

	if (p_enabled && profil_disable() < 0)
		return -1;

	p_samples = (u_short *)samples;
	p_nsamples = size / sizeof(*samples);
	p_offset = offset;
	p_scale = scale;

	act.sa_sigaction = profil_counter;
	sigfillset(&act.sa_mask);
	act.sa_flags = SA_SIGINFO | SA_RESTART;
	if (sigaction(SIGPROF, &act, &p_old_action) < 0) {
		p_samples = NULL;
		return -1;
	}

	hz = sysconf(_SC_CLK_TCK);
	if (hz <= 0 || hz > 1000000)
		hz = 100;
	usec = 1000000 / hz;
	timer.it_interval.tv_sec = 0;
	timer.it_interval.tv_usec = usec;
	timer.it_value = timer.it_interval;
	if (setitimer(ITIMER_PROF, &timer, &p_old_timer) < 0) {
		sigaction(SIGPROF, &p_old_action, NULL);
		p_samples = NULL;
		return -1;
	}
	_gmon_profrate = (int)(1000000 / usec);
	p_enabled = 1;
	return 0;
}

extern const char* getprogname(void) __attribute__((weak));

const char*
_getprogname(void)
{
	if (getprogname != NULL)
		return getprogname();
	return "main";
}

int
sysctl(const int *mib, unsigned int namelen, void *oldp, size_t *oldlenp,
    const void *newp, size_t newlen)
{
	struct clockinfo *ci;

	(void)newp;
	(void)newlen;

	if (namelen != 2 || mib[0] != CTL_KERN || mib[1] != KERN_CLOCKRATE ||
	    oldp == NULL || oldlenp == NULL || *oldlenp < sizeof(*ci))
		return -1;

	ci = oldp;
	memset(ci, 0, sizeof(*ci));
	ci->hz = _gmon_profrate;
	ci->profhz = _gmon_profrate;
	*oldlenp = sizeof(*ci);
	return 0;
}
