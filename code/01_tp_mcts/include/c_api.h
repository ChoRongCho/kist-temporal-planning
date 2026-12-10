// Native session API used by the executable frontend. Handles are owned by tp_create/tp_destroy.
// JSON/error strings are thread-local and borrowed until the next corresponding call.
#pragma once

#ifdef __cplusplus
extern "C" {
#endif

int tp_abi_version(void);
const char* tp_error(void);
void* tp_create(const char* data);
void tp_destroy(void* handle);
const char* tp_decide(void* handle, int depth, double constant, int interval,
                      int iterations, double seconds, int details);
const char* tp_apply(void* handle, int action, int use_override, double override_time);
const char* tp_snapshot(void* handle, int probe);
const char* tp_evaluate(void* handle);
const char* tp_evaluate_score(void* handle);
const char* tp_set_heuristic(void* handle, const char* name);
const char* tp_configure(void* handle,unsigned long long seed,int k);

#ifdef __cplusplus
} // extern "C"
#endif
