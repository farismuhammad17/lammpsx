// Copyright (c) 2026 Faris Muhammad
// SPDX-License-Identifier: MIT

#ifndef PLATFORM_H
#define PLATFORM_H

/* OS layer: POSIX and Windows. Paths are UTF-8. */

#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#ifdef _WIN32
    #ifndef _WIN32_WINNT
        #define _WIN32_WINNT    0x0A00      // Windows 10, for PrefetchVirtualMemory
    #endif
    #ifndef WIN32_LEAN_AND_MEAN
        #define WIN32_LEAN_AND_MEAN
    #endif
    #include <windows.h>
    #include <process.h>
#else
    #include <fcntl.h>
    #include <sys/mman.h>
    #include <pthread.h>
    #include <sys/stat.h>
    #include <unistd.h>
#endif

#include "trajet.h"

typedef struct {
    int64_t size;
    int64_t mtime_sec;
    int64_t mtime_nsec;
} file_stamp_t;

/* One function call on its own thread; run() inline if the thread can't start */
typedef struct {
    void  (*run)(void*);
    void*   arg;
    int     started;
#ifdef _WIN32
    HANDLE  handle;
#else
    pthread_t handle;
#endif
} task_t;

#ifdef _WIN32

/* UTF-8 path as a new UTF-16 string, or NULL */
static wchar_t* wide_path(const char* path) {
    int n = MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, NULL, 0);
    if (n <= 0) return NULL;

    wchar_t* wide = malloc((size_t) n * sizeof(*wide));
    if (wide && MultiByteToWideChar(CP_UTF8, MB_ERR_INVALID_CHARS, path, -1, wide, n) != n) {
        free(wide);
        return NULL;
    }
    return wide;
}

static int64_t page_size(void) {
    SYSTEM_INFO info;
    GetSystemInfo(&info);
    return info.dwPageSize > 0 ? (int64_t) info.dwPageSize : 4096;
}

/*
Maps the file read-only; NULL with *err TJ_OK for an empty file. Windows refuses to
truncate or overwrite it until it is unmapped.
*/
static const char* map_file(const char* path, file_stamp_t* stamp, int* err) {
    *err = TJ_OK;
    wchar_t* wide = wide_path(path);
    if (!wide) {
        *err = TJ_EOPEN;
        return NULL;
    }

    HANDLE handle = CreateFileW(wide, GENERIC_READ,
                                FILE_SHARE_READ | FILE_SHARE_WRITE | FILE_SHARE_DELETE, NULL,
                                OPEN_EXISTING, FILE_FLAG_SEQUENTIAL_SCAN, NULL);
    free(wide);
    if (handle == INVALID_HANDLE_VALUE) {
        *err = TJ_EOPEN;
        return NULL;
    }

    BY_HANDLE_FILE_INFORMATION info;
    if (!GetFileInformationByHandle(handle, &info)) {
        CloseHandle(handle);
        *err = TJ_EOPEN;
        return NULL;
    }

    // 100 ns ticks since 1601
    uint64_t ticks = ((uint64_t) info.ftLastWriteTime.dwHighDateTime << 32)
                   | info.ftLastWriteTime.dwLowDateTime;
    stamp->size       = (int64_t) (((uint64_t) info.nFileSizeHigh << 32) | info.nFileSizeLow);
    stamp->mtime_sec  = (int64_t) (ticks / 10000000) - 11644473600LL;
    stamp->mtime_nsec = (int64_t) (ticks % 10000000) * 100;

    if (stamp->size == 0) {
        CloseHandle(handle);
        return NULL;
    }

    HANDLE mapping = CreateFileMappingW(handle, NULL, PAGE_READONLY, 0, 0, NULL);
    CloseHandle(handle);
    if (!mapping) {
        *err = TJ_EMAP;
        return NULL;
    }

    const char* data = MapViewOfFile(mapping, FILE_MAP_READ, 0, 0, 0);
    CloseHandle(mapping);
    if (!data) *err = TJ_EMAP;
    return data;
}

static void unmap_file(const char* data, int64_t size) {
    (void) size;
    UnmapViewOfFile(data);
}

/* Unlocking unlocked pages drops them from the working set; ERROR_NOT_LOCKED is expected */
static void drop_pages(const char* start, int64_t n) {
    VirtualUnlock((void*) start, (SIZE_T) n);
}

/* Reads the pages into memory in large reads, so the faults on them are soft */
static void fetch_pages(const char* start, int64_t n) {
    WIN32_MEMORY_RANGE_ENTRY range = {(void*) start, (SIZE_T) n};
    PrefetchVirtualMemory(GetCurrentProcess(), 1, &range, 0);
}

// Faulting a page back in costs more on Windows than keeping it, so the index pass keeps them
#define DROP_INDEXED_PAGES  0

static FILE* open_stream(const char* path, const char* mode) {
    wchar_t* wide = wide_path(path);
    wchar_t wide_mode[8];
    int k = 0;
    for (; mode[k] && k < 7; k++) wide_mode[k] = (wchar_t) mode[k];
    wide_mode[k] = 0;

    FILE* f = wide ? _wfopen(wide, wide_mode) : NULL;
    free(wide);
    return f;
}

/* On failure removes from. 0 if it moved. */
static int replace_file(const char* from, const char* to) {
    wchar_t* wide_from = wide_path(from);
    wchar_t* wide_to = wide_path(to);
    int ok = wide_from && wide_to
          && MoveFileExW(wide_from, wide_to, MOVEFILE_REPLACE_EXISTING);
    if (!ok && wide_from) DeleteFileW(wide_from);

    free(wide_from);
    free(wide_to);
    return ok ? 0 : -1;
}

static void remove_file(const char* path) {
    wchar_t* wide = wide_path(path);
    if (wide) DeleteFileW(wide);
    free(wide);
}

static long process_id(void) {
    return (long) GetCurrentProcessId();
}

static DWORD WINAPI task_main(LPVOID task) {
    ((task_t*) task)->run(((task_t*) task)->arg);
    return 0;
}

static void start_task(task_t* task) {
    task->handle  = CreateThread(NULL, 0, task_main, task, 0, NULL);
    task->started = task->handle != NULL;
    if (!task->started) task->run(task->arg);
}

static void wait_task(task_t* task) {
    if (!task->started) return;
    WaitForSingleObject(task->handle, INFINITE);
    CloseHandle(task->handle);
}

#else

static int64_t page_size(void) {
    long size = sysconf(_SC_PAGESIZE);
    return size > 0 ? size : 4096;
}

static const char* map_file(const char* path, file_stamp_t* stamp, int* err) {
    *err = TJ_OK;
    int fd = open(path, O_RDONLY);
    if (fd < 0) {
        *err = TJ_EOPEN;
        return NULL;
    }

    struct stat st;
    if (fstat(fd, &st) != 0) {
        close(fd);
        *err = TJ_EOPEN;
        return NULL;
    }

#ifdef __APPLE__
    stamp->mtime_sec  = (int64_t) st.st_mtimespec.tv_sec;
    stamp->mtime_nsec = (int64_t) st.st_mtimespec.tv_nsec;
#else
    stamp->mtime_sec  = (int64_t) st.st_mtim.tv_sec;
    stamp->mtime_nsec = (int64_t) st.st_mtim.tv_nsec;
#endif
    stamp->size = (int64_t) st.st_size;

    if (stamp->size == 0) {
        close(fd);
        return NULL;
    }

    void* map = mmap(NULL, (size_t) stamp->size, PROT_READ, MAP_PRIVATE, fd, 0);
    close(fd);
    if (map == MAP_FAILED) {
        *err = TJ_EMAP;
        return NULL;
    }
    madvise(map, (size_t) stamp->size, MADV_SEQUENTIAL);
    return map;
}

static void unmap_file(const char* data, int64_t size) {
    munmap((void*) data, (size_t) size);
}

static void drop_pages(const char* start, int64_t n) {
    madvise((void*) start, (size_t) n, MADV_DONTNEED);
}

#define DROP_INDEXED_PAGES  1

/* Linux 5.14+ */
static void fetch_pages(const char* start, int64_t n) {
#ifdef MADV_POPULATE_READ
    madvise((void*) start, (size_t) n, MADV_POPULATE_READ);
#else
    (void) start;
    (void) n;
#endif
}

static FILE* open_stream(const char* path, const char* mode) {
    return fopen(path, mode);
}

/* On failure removes from. 0 if it moved. */
static int replace_file(const char* from, const char* to) {
    if (rename(from, to) == 0) return 0;
    unlink(from);
    return -1;
}

static void remove_file(const char* path) {
    unlink(path);
}

static long process_id(void) {
    return (long) getpid();
}

static void* task_main(void* task) {
    ((task_t*) task)->run(((task_t*) task)->arg);
    return NULL;
}

static void start_task(task_t* task) {
    task->started = pthread_create(&task->handle, NULL, task_main, task) == 0;
    if (!task->started) task->run(task->arg);
}

static void wait_task(task_t* task) {
    if (task->started) pthread_join(task->handle, NULL);
}

#endif

#endif
