#pragma once

#if defined(MERC_SHARED)
    #if defined(_WIN32) || defined(__CYGWIN__)
        #if defined(MERC_EXPORTS)
            #define MERC_API __declspec(dllexport)
        #else
            #define MERC_API __declspec(dllimport)
        #endif
    #elif defined(__GNUC__) || defined(__clang__)
        #define MERC_API __attribute__((visibility("default")))
    #else
        #define MERC_API
    #endif
#else
    #define MERC_API
#endif
