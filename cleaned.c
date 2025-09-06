#include <stdio.h>
#include <stdbool.h>

int func_1(int int_param_1, int int_param_2) {
    int int_var_1 = int_param_1 - (int_param_2);
    return int_var_1;
}

int main() {
    int int_var_1 = 3;
    int int_var_3;
    int_var_3 = func_1(int_var_1, 4);
    printf("%d\n", int_var_3);
    return 0;
}