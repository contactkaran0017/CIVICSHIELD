#ifndef CIVIC_ENGINE_H
#define CIVIC_ENGINE_H
#ifdef _WIN32
#define API __declspec(dllexport)
#else
#define API
#endif
API int civic_priority(int category_code, const char *text, int repeat_count);
API int civic_similarity(const char *a, const char *b);
#endif
