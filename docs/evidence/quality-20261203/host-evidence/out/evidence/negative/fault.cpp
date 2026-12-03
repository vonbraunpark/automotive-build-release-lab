#include <cstdlib>
int main() { void * volatile p = std::malloc(64); (void)p; return 0; }
