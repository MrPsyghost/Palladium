#include "alloc.h"
#include <stdlib.h>
#include <string.h>

#define MAX_ARENAS 16

static int* arenas[MAX_ARENAS];
static int caps[MAX_ARENAS];
static int sps[MAX_ARENAS];

int arena_create(int capacity) {
    for (int i = 0; i < MAX_ARENAS; i++) {
        if (!arenas[i]) {
            arenas[i] = malloc(sizeof(int) * capacity);
            if (!arenas[i]) return -1;

            memset(arenas[i], 0, sizeof(int) * capacity);

            caps[i] = capacity;
            sps[i] = 0;
            return i;
        }
    }
    return -1;
}

void arena_destroy(int a) {
    if (a < 0 || a >= MAX_ARENAS) return;
    free(arenas[a]);
    arenas[a] = NULL;
    caps[a] = 0;
    sps[a] = 0;
}

int alloc(int a, int size) {
    if (a < 0 || a >= MAX_ARENAS || !arenas[a]) return -1;

    int base = sps[a];
    if (base + size > caps[a]) return -1;

    sps[a] += size;
    return base;
}

void free_to(int a, int marker) {
    if (a < 0 || a >= MAX_ARENAS || !arenas[a]) return;

    if (marker < 0) marker = 0;
    if (marker > sps[a]) marker = sps[a];
    sps[a] = marker;
}

int get(int a, int id) {
    if (a < 0 || a >= MAX_ARENAS || !arenas[a]) return 0;
    if (id < 0 || id >= caps[a]) return 0;
    return arenas[a][id];
}

void set(int a, int id, int value) {
    if (a < 0 || a >= MAX_ARENAS || !arenas[a]) return;
    if (id < 0 || id >= caps[a]) return;
    arenas[a][id] = value;
}

int capacity(int a) {
    if (a < 0 || a >= MAX_ARENAS || !arenas[a]) return 0;
    return caps[a];
}

int stack_ptr(int a) {
    if (a < 0 || a >= MAX_ARENAS || !arenas[a]) return 0;
    return sps[a];
}
