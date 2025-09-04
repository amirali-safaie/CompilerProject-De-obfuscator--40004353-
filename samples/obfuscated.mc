int fxz(int x1, int x2) {
    int a39 = x1 - (-x2); // Expression to simplify
    int unused = 1234;     // Dead code
    return a39;
}

int main() {
    int var1 = 3;
    int var2 = 4;
    int useless = 0;       // Dead code
    int obf_result = 0;
    int selector = 1;

    // Control flow to simplify
    while (selector > 0) {
        switch(selector) { // Note: The grammar doesn't have 'switch', so we'll treat it as a special case of if/else logic for now.
                           // For a true implementation, we'd add switch to the grammar. We'll simplify this manually.
            case 1:
                obf_result = fxz(var1, var2);
                selector = 2;
                break;
            case 2:
                printf("%d\n", obf_result); // Assuming printf is a known function
                selector = 0;
                break;
        }
    }

    return 0;
}