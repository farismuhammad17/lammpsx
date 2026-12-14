#ifndef LAMMPSX_H
#define LAMMPSX_H

#include <stdint.h>

#ifdef _WIN32
    #define LX_API __declspec(dllexport)
#else
    #define LX_API __attribute__((visibility("default")))
#endif

#define LX_OK           0
#define LX_EOPEN        1
#define LX_EMAP         2
#define LX_ENOMEM       3
#define LX_EFORMAT      4
#define LX_ERANGE       5
#define LX_ECAPACITY    6
#define LX_EROW         7
#define LX_EID          8
#define LX_ECOLUMN      9
#define LX_EMISSING     10
#define LX_EWIDTH       11
#define LX_EBOX         12

// lx_read_positions flags
#define LX_SCALED       1
#define LX_SHIFT        2

typedef struct lx_file lx_file;

LX_API lx_file*    lx_open           (const char* path, int* err);
LX_API lx_file*    lx_open_cached    (const char* path, const char* index_path, int* err);
LX_API void        lx_close          (lx_file* file);
LX_API int64_t     lx_nframes        (const lx_file* file);
LX_API int64_t     lx_ntruncated     (const lx_file* file);
LX_API int         lx_frame_info     (const lx_file* file, int64_t i, int64_t* timestep, int64_t* n_atoms,
                                      double* box, int* triclinic);
LX_API int64_t     lx_frame_columns  (const lx_file* file, int64_t i, char* buf, int64_t cap);
LX_API int         lx_read           (const lx_file* file, int64_t i, const int32_t* cols, int32_t n_cols,
                                      int sort, double* out, int64_t capacity_rows,
                                      int64_t* error_line);
LX_API int         lx_read_int       (const lx_file* file, int64_t i, const int32_t* cols, int32_t n_cols,
                                      int sort, int64_t* out, int64_t capacity_rows,
                                      int64_t* error_line);
LX_API int         lx_read_ids       (const lx_file* file, int64_t i, const int32_t* cols, int32_t n_cols,
                                      const int64_t* ids, int64_t n_ids, double* out,
                                      int64_t* error_line);
LX_API int         lx_read_positions (const lx_file* file, int64_t i, const int32_t* cols,
                                      int32_t n_cols, int flags, const int64_t* ids,
                                      int64_t n_ids, double* out, int64_t capacity_rows,
                                      int64_t* error_line);
LX_API int         lx_read_text      (const lx_file* file, int64_t i, int32_t col, int sort, char* out,
                                      int32_t width, int64_t capacity_rows, int64_t* longest,
                                      int64_t* error_line);
LX_API int         lx_parse_f64      (const char* text, int64_t n, double* value);
LX_API int         lx_simd           (int enable);
LX_API const char* lx_strerror       (int err);
LX_API int64_t     lx_error_line     (const lx_file* file);

#endif
