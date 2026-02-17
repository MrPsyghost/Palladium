#ifndef ALLOC_H
#define ALLOC_H

#include <stdint.h>

int arena_create(int capacity);
void arena_destroy(int arena);

int alloc(int arena, int size);
void free_to(int arena, int marker);

int get(int arena, int id);
void set(int arena, int id, int value);

int capacity(int arena);
int stack_ptr(int arena);

#endif