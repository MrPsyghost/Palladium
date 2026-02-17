#include <stdio.h>


struct Slot {
    int alive;
    int value;
};

struct Slot arena[1024];

int alloc(int value) {
    for (int i = 0; i < 1024; i++) {
        if (!arena[i].alive) {
            arena[i].alive = 1;
            arena[i].value = value;
            return i;
        }
    }
    return -1;
}

int get(int id) {
    return arena[id].value;
}

int id(struct Slot arena, int size, int value) {
    for (int i = 0; i < size; i++) {
        
    }
}

void set(int id, int v) {
    arena[id].value = v;
}

void free_id(int id) {
    arena[id].alive = 0;
}

int main() {
    
    return 0;
}