#include <stdio.h>
#include <stdbool.h>

int fxz(int x1, int x2) {
    int a39 = x1 - (-x2); // Expression simplification
    int l = x1 - (-x2) - (-x1); // Complex expression simplification
    int unused = 1234; // Dead code
    return a39;
}

int main() {
    int var1 = 3;
    int dafdsfdsf ;
    dafdsfdsf = dafdsfdsf +5;
    bool qwe = true;
    qwe = false;
    char  lk = 'q';
    lk = 'w';
    int useless = 0; // Dead code
    int obf_result;
    
    { // Nested block to be merged
        obf_result = fxz(var1, 4); 
    }

    printf("%d\n", obf_result); 
    return 0;
}