#ifndef BIONIC_STATIC_CLANG_BUILTINS_H
#define BIONIC_STATIC_CLANG_BUILTINS_H

#ifndef __clang__

#define __builtin_memset_inline(p, v, n) __builtin_memset(p, v, n)

#define __builtin_align_up(value, alignment) \
    ((__typeof__(value))((((__UINTPTR_TYPE__)(value)) + ((alignment) - 1)) & \
                         ~((__UINTPTR_TYPE__)(alignment) - 1)))

#define __builtin_align_down(value, alignment) \
    ((__typeof__(value))(((__UINTPTR_TYPE__)(value)) & ~((__UINTPTR_TYPE__)(alignment) - 1)))

#ifdef __cplusplus
#define __auto_type auto

enum memory_order {
  memory_order_relaxed = __ATOMIC_RELAXED,
  memory_order_consume = __ATOMIC_CONSUME,
  memory_order_acquire = __ATOMIC_ACQUIRE,
  memory_order_release = __ATOMIC_RELEASE,
  memory_order_acq_rel = __ATOMIC_ACQ_REL,
  memory_order_seq_cst = __ATOMIC_SEQ_CST,
};

#define _Atomic(T) T

typedef bool atomic_bool;
typedef char atomic_char;
typedef signed char atomic_schar;
typedef unsigned char atomic_uchar;
typedef short atomic_short;
typedef unsigned short atomic_ushort;
typedef int atomic_int;
typedef unsigned int atomic_uint;
typedef long atomic_long;
typedef unsigned long atomic_ulong;
typedef long long atomic_llong;
typedef unsigned long long atomic_ullong;
typedef __INTPTR_TYPE__ atomic_intptr_t;
typedef __UINTPTR_TYPE__ atomic_uintptr_t;
typedef __SIZE_TYPE__ atomic_size_t;
typedef __PTRDIFF_TYPE__ atomic_ptrdiff_t;
typedef __INT8_TYPE__ atomic_int8_t;
typedef __UINT8_TYPE__ atomic_uint8_t;
typedef __INT16_TYPE__ atomic_int16_t;
typedef __UINT16_TYPE__ atomic_uint16_t;
typedef __INT32_TYPE__ atomic_int32_t;
typedef __UINT32_TYPE__ atomic_uint32_t;
typedef __INT64_TYPE__ atomic_int64_t;
typedef __UINT64_TYPE__ atomic_uint64_t;
typedef __INT_LEAST8_TYPE__ atomic_int_least8_t;
typedef __UINT_LEAST8_TYPE__ atomic_uint_least8_t;
typedef __INT_LEAST16_TYPE__ atomic_int_least16_t;
typedef __UINT_LEAST16_TYPE__ atomic_uint_least16_t;
typedef __INT_LEAST32_TYPE__ atomic_int_least32_t;
typedef __UINT_LEAST32_TYPE__ atomic_uint_least32_t;
typedef __INT_LEAST64_TYPE__ atomic_int_least64_t;
typedef __UINT_LEAST64_TYPE__ atomic_uint_least64_t;
typedef __INT_FAST8_TYPE__ atomic_int_fast8_t;
typedef __UINT_FAST8_TYPE__ atomic_uint_fast8_t;
typedef __INT_FAST16_TYPE__ atomic_int_fast16_t;
typedef __UINT_FAST16_TYPE__ atomic_uint_fast16_t;
typedef __INT_FAST32_TYPE__ atomic_int_fast32_t;
typedef __UINT_FAST32_TYPE__ atomic_uint_fast32_t;
typedef __INT_FAST64_TYPE__ atomic_int_fast64_t;
typedef __UINT_FAST64_TYPE__ atomic_uint_fast64_t;
typedef __INTMAX_TYPE__ atomic_intmax_t;
typedef __UINTMAX_TYPE__ atomic_uintmax_t;
typedef __WCHAR_TYPE__ atomic_wchar_t;
typedef __CHAR16_TYPE__ atomic_char16_t;
typedef __CHAR32_TYPE__ atomic_char32_t;

template <typename T, typename V> void atomic_store_explicit(T* p, V v, memory_order o) {
  __atomic_store_n(p, static_cast<T>(v), o);
}
template <typename T, typename V> void atomic_store(T* p, V v) {
  __atomic_store_n(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T> T atomic_load_explicit(const T* p, memory_order o) {
  return __atomic_load_n(p, o);
}
template <typename T> T atomic_load(const T* p) {
  return __atomic_load_n(p, __ATOMIC_SEQ_CST);
}
template <typename T, typename V> T atomic_exchange_explicit(T* p, V v, memory_order o) {
  return __atomic_exchange_n(p, static_cast<T>(v), o);
}
template <typename T, typename V> T atomic_exchange(T* p, V v) {
  return __atomic_exchange_n(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T, typename V> bool atomic_compare_exchange_strong_explicit(
    T* p, T* e, V d, memory_order s, memory_order f) {
  return __atomic_compare_exchange_n(p, e, static_cast<T>(d), false, s, f);
}
template <typename T, typename V> bool atomic_compare_exchange_strong(T* p, T* e, V d) {
  return __atomic_compare_exchange_n(p, e, static_cast<T>(d), false, __ATOMIC_SEQ_CST,
                                     __ATOMIC_SEQ_CST);
}
template <typename T, typename V> bool atomic_compare_exchange_weak_explicit(
    T* p, T* e, V d, memory_order s, memory_order f) {
  return __atomic_compare_exchange_n(p, e, static_cast<T>(d), true, s, f);
}
template <typename T, typename V> bool atomic_compare_exchange_weak(T* p, T* e, V d) {
  return __atomic_compare_exchange_n(p, e, static_cast<T>(d), true, __ATOMIC_SEQ_CST,
                                     __ATOMIC_SEQ_CST);
}
template <typename T, typename V> T atomic_fetch_add_explicit(T* p, V v, memory_order o) {
  return __atomic_fetch_add(p, static_cast<T>(v), o);
}
template <typename T, typename V> T atomic_fetch_add(T* p, V v) {
  return __atomic_fetch_add(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T, typename V> T atomic_fetch_sub_explicit(T* p, V v, memory_order o) {
  return __atomic_fetch_sub(p, static_cast<T>(v), o);
}
template <typename T, typename V> T atomic_fetch_sub(T* p, V v) {
  return __atomic_fetch_sub(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T, typename V> T atomic_fetch_or_explicit(T* p, V v, memory_order o) {
  return __atomic_fetch_or(p, static_cast<T>(v), o);
}
template <typename T, typename V> T atomic_fetch_or(T* p, V v) {
  return __atomic_fetch_or(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T, typename V> T atomic_fetch_and(T* p, V v) {
  return __atomic_fetch_and(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T, typename V> T atomic_fetch_xor(T* p, V v) {
  return __atomic_fetch_xor(p, static_cast<T>(v), __ATOMIC_SEQ_CST);
}
template <typename T, typename V> void atomic_init(T* p, V v) {
  __atomic_store_n(p, static_cast<T>(v), __ATOMIC_RELAXED);
}
#define ATOMIC_VAR_INIT(value) (value)
typedef struct { bool value; } atomic_flag;
#define ATOMIC_FLAG_INIT {false}
inline bool atomic_flag_test_and_set(volatile atomic_flag* p) {
  return __atomic_test_and_set(&p->value, __ATOMIC_SEQ_CST);
}
inline bool atomic_flag_test_and_set_explicit(volatile atomic_flag* p, memory_order o) {
  return __atomic_test_and_set(&p->value, o);
}
inline void atomic_flag_clear(volatile atomic_flag* p) {
  __atomic_clear(&p->value, __ATOMIC_SEQ_CST);
}
inline void atomic_flag_clear_explicit(volatile atomic_flag* p, memory_order o) {
  __atomic_clear(&p->value, o);
}
template <typename T, typename V> T atomic_fetch_and_explicit(T* p, V v, memory_order o) {
  return __atomic_fetch_and(p, static_cast<T>(v), o);
}
template <typename T, typename V> T atomic_fetch_xor_explicit(T* p, V v, memory_order o) {
  return __atomic_fetch_xor(p, static_cast<T>(v), o);
}
inline void atomic_thread_fence(memory_order o) { __atomic_thread_fence(o); }
inline void atomic_signal_fence(memory_order o) { __atomic_signal_fence(o); }
#endif

#define __builtin_align_is_aligned(value, alignment) \
    ((((__UINTPTR_TYPE__)(value)) & ((__UINTPTR_TYPE__)(alignment) - 1)) == 0)

#endif

#endif
