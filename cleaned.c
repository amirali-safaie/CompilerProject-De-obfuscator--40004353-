#include <stdio.h>
#include <stdbool.h>

int func_1(int int_param_1, int int_param_2) {
    int int_var_1 = int_param_1 - (int_param_2);
    return int_var_1;
}

int main() {
    int int_var_1 = 3;
    int int_var_2;
    int_var_2 = int_var_2 + 5;
    bool bool_var_1 = true;
    bool_var_1 = false;
    char char_var_1 = 'q';
    char_var_1 = 'w';
    int int_var_4;
    int_var_4 = func_1(int_var_1, 4);
    printf("%d\n", int_var_4);
    return 0;
}