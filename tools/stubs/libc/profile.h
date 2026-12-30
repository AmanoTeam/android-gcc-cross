#ifndef _GMON_PROFILE_H_
#define _GMON_PROFILE_H_

#include <stddef.h>
#include <stdint.h>
#include <sys/types.h>

#define rounddown(x, y)	((x) & ~((y) - 1))

#define _mcount		__mcount_internal
#define __uintfptr_t	uintptr_t

#if defined(__x86_64__)
#include "profile_amd64.h"
#elif defined(__i386__)
#include "profile_i386.h"
#elif defined(__arm__)
#define mcount		__mcount_internal
#include "profile_arm.h"
#elif defined(__aarch64__)
#include "profile_arm64.h"
#elif defined(__riscv)
#define mcount		__mcount_internal
#include "profile_riscv.h"
#else
#error "unsupported profiling architecture"
#endif

#undef FUNCTION_ALIGNMENT
#define FUNCTION_ALIGNMENT 4

#if defined(__x86_64__)

#define MCOUNT_GCC __asm__( \
"	.globl	mcount			\n" \
"	.set	mcount, .mcount		\n" \
"	.globl	_mcount			\n" \
"	.set	_mcount, __mcount_internal	\n" \
"	.p2align 4,0x90			\n" \
"	.globl	__fentry__		\n" \
"	.type	__fentry__,@function	\n" \
"__fentry__:				\n" \
"	subq	$64,%rsp		\n" \
"	movq	%rax,(%rsp)		\n" \
"	movq	%rcx,8(%rsp)		\n" \
"	movq	%rdx,16(%rsp)		\n" \
"	movq	%rsi,24(%rsp)		\n" \
"	movq	%rdi,32(%rsp)		\n" \
"	movq	%r8,40(%rsp)		\n" \
"	movq	%r9,48(%rsp)		\n" \
"	movq	64(%rsp),%rsi		\n" \
"	movq	72(%rsp),%rdi		\n" \
"	call	__mcount_internal	\n" \
"	movq	48(%rsp),%r9		\n" \
"	movq	40(%rsp),%r8		\n" \
"	movq	32(%rsp),%rdi		\n" \
"	movq	24(%rsp),%rsi		\n" \
"	movq	16(%rsp),%rdx		\n" \
"	movq	8(%rsp),%rcx		\n" \
"	movq	(%rsp),%rax		\n" \
"	addq	$64,%rsp		\n" \
"	ret				\n" \
"	.size	__fentry__, . - __fentry__")

#elif defined(__i386__)

#define MCOUNT_GCC __asm__( \
"	.globl	mcount			\n" \
"	.set	mcount, .mcount		\n")

#elif defined(__arm__)

#ifdef __thumb2__
#define GMON_ARM_STATE	".thumb\n"
#else
#define GMON_ARM_STATE	".arm\n"
#endif

#define MCOUNT_GCC __asm__( \
"	.text				\n" \
"	.align	2				\n" \
"	.syntax unified			\n" \
GMON_ARM_STATE \
"	.global	__gnu_mcount_nc		\n" \
"	.type	__gnu_mcount_nc,%function	\n" \
"__gnu_mcount_nc:			\n" \
"	push	{r0, r1, r2, r3, lr}	\n" \
"	bic	r1, lr, #1			\n" \
"	ldr	r0, [sp, #20]			\n" \
"	bic	r0, r0, #1			\n" \
"	bl	__mcount_internal	\n" \
"	pop	{r0, r1, r2, r3, ip, lr}	\n" \
"	bx	ip				\n" \
"	.size	__gnu_mcount_nc, . - __gnu_mcount_nc\n" \
"	.globl	mcount			\n" \
"	.set	mcount, __mcount_internal")

#elif defined(__aarch64__) || defined(__riscv)

#define MCOUNT_GCC \
void \
_mcount(uintfptr_t frompc) \
{ \
	__mcount_internal(frompc, (uintfptr_t)__builtin_return_address(0)); \
}

#endif

#endif
