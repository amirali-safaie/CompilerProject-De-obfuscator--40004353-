#include <stdio.h>
#include <stdbool.h> // For bool, true, false

int fxz(int x1, int x2) {
    int a39 = x1 - (-x2);
    
    int  l2 = x1 -(-x2) - ( -x1) + 6;
    l2 = l2 + 1;

    int unused = 1234;
    return a39;
}

int main() {
    int var1 = 3;
    int var2 = 4;
    int useless = 0;
    int y = 5 ;
    int obf_result;
    obf_result = 0;
    int selector;
    selector = 1;

    int z = 6;
    z = z+6 ;
    while (selector > 0) {
        if (selector == 1) {
            {
            obf_result = fxz(var1, var2);
            selector = 2;
            }
        } else {
            if (selector == 2) {
                 printf("%d\n", obf_result); 
                selector = 0;
            }
        }
    }
    return 0;
}