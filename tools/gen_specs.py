# Generated objective questions. For 'out' questions the correct answer is COMPUTED by compiling and running the code.
# Format: (topic, difficulty, kind, stem, code, correct_or_None, [(distractor, reason), ...], explanation)
# kind: 'out' = output prediction (answer computed), 'mc' = conceptual (correct given), 'tf' = true/false (correct = 'True'/'False'), 'num' = numeric/short answer
S = []
def Q(topic, diff, kind, stem, code, correct, wrong, explain):
    S.append(dict(topic=topic, diff=diff, kind=kind, stem=stem, code=code, correct=correct, wrong=wrong, explain=explain))

IN = "(Inside main(), with <stdio.h> and <stdint.h> included.)"

# ---------------- L1: source to program, printf, escapes, errors ----------------
Q('Getting Started & printf', 'easy', 'out', 'What does this code print?', 'printf("A\\tB\\nC");', None,
  [('A B C', '\\t and \\n are escape sequences: \\t is a tab and \\n starts a new line, they are not printed literally.'),
   ('A\\tB\\nC', 'The compiler converts the escape sequences; the backslashes are not printed.'),
   ('AB\nC', 'The \\t really does insert a tab between A and B (it is not nothing).')],
  '\\t outputs a tab between A and B, and \\n moves the cursor to the next line before C.')
Q('Getting Started & printf', 'medium', 'out', 'What does this code print?', 'printf("C:\\\\labs\\\\week1");', None,
  [('C:\\\\labs\\\\week1', 'In the source each \\\\ is ONE backslash in the output, so the doubled backslashes are not printed twice.'),
   ('C:labsweek1', 'Writing \\\\ prints a single backslash, so the backslashes are kept.'),
   ('C:\\labs\\week1 ', 'Close, but there is no trailing space; the string ends exactly after "week1".')],
  'To print a backslash you must write \\\\ in a C string. Each pair produces one backslash.')
Q('Getting Started & printf', 'medium', 'mc', 'A program builds without errors but the linker reports: undefined reference to `main\'. The source file contains a function written as Main(void). What is the cause?', '',
  'C is case-sensitive: the entry point must be spelled main in lowercase.',
  [('The compiler does not support functions that return int', 'int is a perfectly valid return type for main. The problem is the spelling of the name.'),
   ('A semicolon is missing after Main', 'A missing semicolon would be a COMPILER error, not a linker error.'),
   ('stdio.h was not included', 'A missing header causes warnings or errors for printf, not an undefined reference to main.')],
  '"Main" compiles as an ordinary function. The linker, however, looks for the symbol main and cannot find it. This is Lab 1 Task 3.')
Q('Getting Started & printf', 'medium', 'mc', 'Which stage of building a C program reports "undefined reference"?', '',
  'The linker', [('The preprocessor', 'The preprocessor only handles # directives such as #include and #define.'), ('The compiler (syntax check)', 'The compiler reports syntax and type errors. A function that is declared but never defined only fails when the pieces are joined.'), ('The program at run time', 'The program is never produced, so it cannot run.')],
  'Stages: preprocess, compile, assemble, link. Missing function definitions are discovered when the linker combines the object files.')
Q('Getting Started & printf', 'easy', 'mc', 'Which printf call prints the text  Power = 5%  (including the percent sign)?', '',
  'printf("Power = 5%%");', [('printf("Power = 5%");', 'A single % starts a format specifier. A lone % at the end is invalid.'), ('printf("Power = 5\\%");', 'Backslash is the escape for string characters, not for %. Percent is escaped by doubling it.'), ('printf("Power = 5%d");', '%d expects an int argument and prints a number instead of a percent sign.')],
  'In a printf format string, %% prints one percent sign.')
Q('Getting Started & printf', 'medium', 'out', 'What does this code print? ' + IN, 'printf("%d %d\\n", 7 / 2, 7 % 2);', None,
  [('3.5 1', 'Both operands are int, so 7 / 2 is integer division and gives 3, not 3.5.'), ('4 1', 'Integer division truncates toward zero; it does not round up.'), ('3 3', '7 % 2 is the remainder, which is 1.')],
  'Integer division discards the fraction (7 / 2 = 3) and % gives the remainder (7 % 2 = 1).')
Q('Getting Started & printf', 'medium', 'out', 'What does this code print? ' + IN, 'double v = 3.3;\nprintf("%.1f|%5.2f|%-6.1f|\\n", v, v, v);', None,
  [('3.3|3.30|3.3|', 'Width fields pad the output: %5.2f is padded to 5 characters and %-6.1f to 6 characters.'), ('3.3|3.3|3.3|', '%5.2f prints two decimals (3.30) and pads to width 5.'), ('3.3|  3.30|3.3   |', 'Count the padding: "3.30" is already 4 characters, so %5.2f adds only ONE leading space.')],
  '%5.2f gives width 5 with 2 decimals, right-aligned (" 3.30"). The minus flag in %-6.1f left-aligns inside width 6 ("3.3   ").')
Q('Getting Started & printf', 'hard', 'mc', 'In Lab 1 the code printf("Supply: %d V\\n", 3.3); builds but prints a wrong value. Why is this dangerous?', '',
  'The format specifier (%d) does not match the argument type (double), so printf reads the data incorrectly; the compiler may only warn.',
  [('printf cannot print numbers with a decimal point', 'It can, using %f or %.1f.'), ('3.3 is converted to the integer 3 automatically', 'printf does not convert arguments to match the specifier; the bits of the double are misread.'), ('The program will not compile', 'GCC compiles it and only warns with -Wall, which is why you should read warnings.')],
  'printf trusts the format string. Mismatched specifiers cause undefined behaviour. Always build with warnings on and read them.')

# ---------------- L2: types, arithmetic, conversions ----------------
Q('Types & Arithmetic', 'easy', 'out', 'What does this code print? ' + IN, 'int a = 9, b = 5;\nprintf("%d\\n", a / b);', None,
  [('1.8', 'Both operands are int, so the result is an int.'), ('2', 'Integer division truncates (9/5 = 1.8 becomes 1), it does not round.'), ('4', '4 is the remainder (a % b).')],
  'This is "why 9 / 5 equals 1 in C" from Lecture 2: integer division discards the fraction.')
Q('Types & Arithmetic', 'medium', 'out', 'What does this code print? ' + IN, 'double f = 9 / 5 * 100 + 32;\nprintf("%.1f\\n", f);', None,
  [('212.0', 'That is what the formula would give with real division, but 9 / 5 is integer division = 1.'), ('132.0', 'Check the order: 9 / 5 = 1, then 1 * 100 = 100, then + 32 = 132 ... compare with the true output.'), ('180.0', 'Multiplication and division are left to right; 9 / 5 happens first.')],
  '9 / 5 is evaluated first and both operands are int, so it is 1. Then 1 * 100 + 32 is 132. The assignment to double happens too late to save the fraction.')
Q('Types & Arithmetic', 'medium', 'out', 'What does this code print? ' + IN, 'double r = 9.0 / 5;\nint n = 9 / 5;\nprintf("%.2f %d\\n", r, n);', None,
  [('1.00 1', 'One operand is the double 9.0, so the division is done in floating point and r is 1.80.'), ('1.80 1.8', 'n is an int, so it holds 1 and %d prints 1.'), ('1.80 2', 'Integer division truncates; it does not round to 2.')],
  'Mixing a double with an int promotes the int, giving real division. When both are int the fraction is lost.')
Q('Types & Arithmetic', 'medium', 'out', 'What does this code print? ' + IN, 'uint8_t x = 250;\nx = x + 10;\nprintf("%u\\n", (unsigned)x);', None,
  [('260', 'uint8_t holds 0 to 255. 260 does not fit, so it wraps around.'), ('255', 'Unsigned types wrap around; they do not saturate at the maximum.'), ('10', '250 + 10 = 260, and 260 mod 256 = 4, not 10.')],
  'An unsigned 8-bit value wraps modulo 256: 260 - 256 = 4.')
Q('Types & Arithmetic', 'hard', 'out', 'What does this code print? ' + IN, 'int8_t a = 127;\na++;\nprintf("%d\\n", a);', None,
  [('128', 'int8_t only holds -128 to 127.'), ('127', 'The increment does take place, the value wraps.'), ('0', 'Wrap-around from 127 goes to the most negative value, not to 0.')],
  'Strictly, converting 128 back into int8_t is implementation-defined in C, but on every normal compiler it wraps to -128 (two\'s complement).')
Q('Types & Arithmetic', 'medium', 'out', 'What does this code print? ' + IN, 'uint16_t count = 2048;\nuint32_t mv = (uint32_t)count * 3300u / 4095u;\nprintf("%lu\\n", (unsigned long)mv);', None,
  [('0', 'That happens when the fraction is lost first, e.g. count / 4095 * 3300. Here the multiplication comes first.'), ('1650', 'The exact value is 1651.6...; integer division truncates the .6 away so 1650 is not it... check the computed result.'), ('2048', 'This ignores the scaling by 3300/4095 entirely.'), ('1651', 'The exact value is 1650.4; integer division truncates, it does not round.')],
  'Multiply first, then divide, using a 32-bit type so 2048 * 3300 = 6 758 400 does not overflow a 16-bit variable. Integer division truncates the result.')
Q('Types & Arithmetic', 'medium', 'out', 'What does this code print? ' + IN, 'int x = 7;\nprintf("%d %d %d\\n", x / 2, (double)x / 2 > 3, (int)(x / 2.0));', None,
  [('3 3.5 3', 'A comparison produces 0 or 1 in C, not 3.5.'), ('3.5 1 3', 'x / 2 is integer division = 3. Only (double)x / 2 is a real division.'), ('3 0 4', '3.5 > 3 is true (1); (int)3.5 truncates to 3, not 4.')],
  'x / 2 = 3 (both int). (double)x / 2 = 3.5, which is > 3, so the comparison gives 1. (int)(3.5) truncates to 3.')
Q('Types & Arithmetic', 'easy', 'tf', 'True or false: the C expression 5 / 2 evaluates to 2.5.', '', 'False',
  [], 'False. Both operands are int, so the result is the int 2. Write 5.0 / 2 to get 2.5.')
Q('Types & Arithmetic', 'medium', 'tf', 'True or false: in C, int x = 3.9; stores 4 in x because the value is rounded.', '', 'False',
  [], 'False. Converting a double to an int truncates toward zero, so x becomes 3.')
Q('Types & Arithmetic', 'medium', 'out', 'What does this code print? ' + IN, 'printf("%zu %zu %zu\\n", sizeof(char), sizeof(int32_t), sizeof(double));', None,
  [('1 2 4', 'int32_t is exactly 32 bits = 4 bytes, and double is 8 bytes.'), ('1 4 4', 'double is 8 bytes (64-bit IEEE 754).'), ('8 32 64', 'sizeof returns bytes, not bits.')],
  'sizeof gives bytes: char is 1, int32_t is 4 (32 bits), double is 8.')
Q('Types & Arithmetic', 'hard', 'out', 'What does this code print? ' + IN, 'double d = 0.1 + 0.2;\nprintf("%d\\n", d == 0.3);', None,
  [('1', 'Floating-point cannot store 0.1 or 0.2 exactly; the sum is not exactly equal to 0.3.'), ('0.3', 'The comparison yields only 0 or 1.'), ('true', 'C has no "true" output from %d; it prints 0 or 1.')],
  'Never compare doubles with ==. 0.1 + 0.2 is 0.30000000000000004, which is not equal to 0.3, so the comparison gives 0.')
Q('Types & Arithmetic', 'easy', 'out', 'What does this code print? ' + IN, 'printf("%d\\n", 2 + 3 * 4);', None,
  [('20', 'Multiplication has higher precedence than addition.'), ('9', 'That adds all three numbers (2 + 3 + 4) and ignores the operators.'), ('24', '2 + 3 * 4 is not 2 * 3 * 4.')],
  '* binds tighter than +: 3 * 4 = 12, then 2 + 12 = 14.')
Q('Types & Arithmetic', 'hard', 'out', 'What does this code print? ' + IN, 'int a = -7, b = 2;\nprintf("%d %d\\n", a / b, a % b);', None,
  [('-4 1', 'Since C99 division truncates toward zero: -7 / 2 = -3, not -4.'), ('-3 1', 'The remainder takes the sign of the dividend: -7 % 2 = -1.'), ('-3.5 -1', 'Both are int operations, so there are no fractions.')],
  'C99 guarantees truncation toward zero, and (a / b) * b + a % b == a. So -7 / 2 = -3 and -7 % 2 = -1.')
Q('Types & Arithmetic', 'medium', 'mc', 'You need the number of mV for an ADC count using integer arithmetic only (counts up to 4095, VREF = 3300 mV). Which expression is correct and does not overflow a 16-bit int?', '',
  '(uint32_t)count * 3300u / 4095u', [('count / 4095 * 3300', 'count / 4095 is 0 for every count below 4095, so the result is almost always 0.'), ('count * 3300 / 4095  (with count and 3300 both 16-bit)', 'count * 3300 can reach 13 513 500, far beyond a 16-bit range, so it overflows.'), ('count * (3300 / 4095)', '3300 / 4095 is 0 in integer arithmetic, so the whole result is 0.')],
  'Multiply before dividing, and widen to 32 bits first. This is Lab 2 Task 2.')

# ---------------- L3: decisions & bitwise ----------------
Q('Decisions & Bitwise', 'easy', 'out', 'What does this code print? ' + IN, 'int x = 5;\nif (x > 3)\n    printf("A");\nelse if (x > 1)\n    printf("B");\nprintf("C");', None,
  [('AB', 'B belongs to the else-if, which is skipped when the first condition is true.'), ('A', 'printf("C") is outside the if/else, so it always runs.'), ('ABC', 'The else-if branch is skipped when the first test is true.')],
  'The if/else chain runs only the first true branch (A). printf("C") is a separate statement and always runs.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'int x = 2;\nif (x == 2)\n    printf("two ");\n    printf("check ");\nif (x = 3)\n    printf("three");', None,
  [('two three', 'The second printf is not part of the first if (no braces), and it always runs.'), ('two check', 'x = 3 is an ASSIGNMENT whose value is 3 (true), so "three" is printed.'), ('check three', 'x == 2 is true, so "two " IS printed.')],
  'Without braces only the first statement belongs to the if. And if (x = 3) assigns 3 to x, which is non-zero and therefore true.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'int n = 3;\nswitch (n) {\ncase 1: printf("one ");\ncase 3: printf("three ");\ncase 4: printf("four ");\n    break;\ncase 5: printf("five ");\n}', None,
  [('three', 'Without break, execution falls through into the next case.'), ('three four five', 'The break after case 4 stops the fall-through, so five is not reached.'), ('one three four', 'Matching starts at case 3, not at the first case.')],
  'The switch jumps to case 3 and keeps running until a break: "three " then "four ", then break.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'int a = 0, b = 5;\nif (a != 0 && b / a > 1)\n    printf("yes");\nelse\n    printf("no");', None,
  [('yes', 'a != 0 is false, so the && result is false.'), ('A crash from dividing by zero', '&& short-circuits: when the left side is false the right side is never evaluated.'), ('yesno', 'Only one branch of an if/else runs.')],
  'Short-circuit evaluation: because a != 0 is false, b / a is never evaluated, so no division by zero happens.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'int i = 5;\nint a = i++;\nint b = ++i;\nprintf("%d %d %d\\n", a, b, i);', None,
  [('6 7 7', 'a = i++ stores the OLD value (5) before incrementing.'), ('5 6 7', '++i increments first, so b is 7, not 6.'), ('5 7 6', 'After both statements i has been incremented twice (5 -> 6 -> 7).')],
  'i++ yields the old value (a = 5, i becomes 6). ++i increments first (i becomes 7, b = 7).')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'int r = (7 > 3) + (2 == 2) + (5 < 1);\nprintf("%d\\n", r);', None,
  [('3', '5 < 1 is false, which is 0.'), ('1', 'Two comparisons are true, each giving 1.'), ('true', 'Comparisons evaluate to the int 1 or 0 in C.')],
  'Relational operators produce 1 (true) or 0 (false). 1 + 1 + 0 = 2.')
Q('Decisions & Bitwise', 'easy', 'out', 'What does this code print? ' + IN, 'printf("0x%02X\\n", 0x0F & 0x3C);', None,
  [('0x3F', 'That is the OR of the two values; & keeps only bits set in BOTH.'), ('0x33', 'That is the XOR (bits that differ), not the AND.'), ('0x0F', 'Only the bits common to 0x0F and 0x3C survive.')],
  '0x0F = 00001111 and 0x3C = 00111100. Bits set in both: 00001100 = 0x0C.')
Q('Decisions & Bitwise', 'easy', 'out', 'What does this code print? ' + IN, 'printf("0x%02X\\n", 0x0F | 0x30);', None,
  [('0x00', 'OR sets a bit if it is set in either value.'), ('0x3F', None), ('0x3E', '0x0F has all four low bits set, so bit 0 of the result is set.'), ('0x30', 'OR keeps the bits of BOTH operands, not only the second one.')],
  'OR combines bits: 00001111 | 00110000 = 00111111 = 0x3F.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'uint8_t port = 0x81;\nport ^= 0x01;\nprintf("0x%02X\\n", (unsigned)port);', None,
  [('0x81', 'XOR flips the selected bit; it does not leave the value unchanged unless the mask is 0.'), ('0x01', 'XOR with 0x01 flips only bit 0; bit 7 stays as it was.'), ('0x82', 'XOR does not add; it flips the bit.')],
  '^= toggles bits: 10000001 ^ 00000001 = 10000000 = 0x80.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'uint8_t port = 0xFF;\nport &= ~(1u << 3);\nprintf("0x%02X\\n", (unsigned)port);', None,
  [('0x08', '~(1<<3) has every bit set EXCEPT bit 3, so AND keeps everything else.'), ('0xF7', None), ('0x00', 'Only bit 3 is cleared. The other bits stay.'), ('0x7F', 'That would clear bit 7; the mask here is bit 3.')],
  'To CLEAR a bit: AND with the inverted mask. ~(1<<3) = ...11110111, so 0xFF becomes 0xF7.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'printf("%d %d %d\\n", 1 << 4, 0x80 >> 7, 0xB7 >> 4);', None,
  [('4 7 11', 'x << n multiplies by 2 to the power n: 1 << 4 is 16.'), ('16 1 12', '0xB7 >> 4 leaves the upper nibble: 0xB = 11.'), ('8 1 11', '1 << 4 is 16 (bit 4 set), not 8.')],
  '1 << 4 = 16. 0x80 >> 7 = 1. 0xB7 >> 4 = 0x0B = 11.')
Q('Decisions & Bitwise', 'hard', 'out', 'What does this code print? ' + IN, 'uint8_t status = 0xB7;\nunsigned gain = (status >> 4) & 3u;\nunsigned err = (status >> 1) & 1u;\nprintf("%u %u\\n", gain, err);', None,
  [('11 1', '(status >> 4) leaves 0xB = 1011; the mask 3u keeps only the two low bits.'), ('3 0', '0xB7 = 10110111. Bit 1 is 1, so err = 1.'), ('2 0', 'Gain bits 5..4 are "11" = 3. Err (bit 1) is 1.')],
  '0xB7 = 1011 0111. Bits 5..4 are 11 = 3 (the mask 3u keeps two bits). Bit 1 is 1.')
Q('Decisions & Bitwise', 'hard', 'out', 'What does this code print? ' + IN, 'int16_t raw = (int16_t)((0xFE << 8) | 0x0C);\nprintf("%d\\n", raw);', None,
  [('65036', 'The 16-bit pattern 0xFE0C is stored in a SIGNED int16_t, so bit 15 makes it negative.'), ('254', '0xFE << 8 is not 254; the bytes are joined side by side.'), ('-50', 'raw / 10.0 would give -50.0 degC but this code prints the raw integer.')],
  '0xFE0C as a signed 16-bit two\'s-complement number is 65036 - 65536 = -500. (Challenge in Lab 3: raw / 10.0 = -50.0 degC.)')
Q('Decisions & Bitwise', 'medium', 'mc', 'Which statement turns OFF the fan on bit 7 of a port register and leaves all other bits unchanged?', '',
  'port &= ~(1u << 7);', [('port |= (1u << 7);', 'OR with the mask SETS the bit (turns it on).'), ('port ^= (1u << 7);', 'XOR toggles: it would turn the fan ON if it was off.'), ('port &= (1u << 7);', 'This clears every bit EXCEPT bit 7.')],
  'Set: |= mask. Clear: &= ~mask. Toggle: ^= mask. Test: (port & mask).')
Q('Decisions & Bitwise', 'medium', 'tf', 'True or false: the condition if (x = 5) compares x with 5.', '', 'False',
  [], 'False. = assigns. The comparison operator is ==. The condition if (x = 5) assigns 5 to x and is always true.')
Q('Decisions & Bitwise', 'medium', 'tf', 'True or false: in a switch statement, if you omit break at the end of a case, execution continues into the next case.', '', 'True',
  [], 'True. This is called fall-through.')
Q('Decisions & Bitwise', 'hard', 'mc', 'Which expression is true only when bit 2 of the byte status is SET?', '',
  '(status & (1u << 2)) != 0', [('status | (1u << 2)', 'This is a bit SET operation; it is non-zero whenever any bit is set at all.'), ('status && (1u << 2)', 'Logical AND tests the whole value, not bit 2.'), ('status ^ (1u << 2)', 'XOR with the mask toggles; the result is non-zero in almost every case.')],
  'To TEST a bit, AND with a mask and compare with zero. & is bitwise; && is logical.')
Q('Decisions & Bitwise', 'medium', 'out', 'What does this code print? ' + IN, 'int v = 12;\nprintf("%s\\n", (v > 10) ? "high" : "low");', None,
  [('low', 'v > 10 is true, so the first alternative is chosen.'), ('1', 'The ?: operator yields one of the two strings, not the condition result.'), ('high low', 'The conditional operator evaluates only one branch.')],
  'cond ? a : b yields a when cond is true and b otherwise.')

# ---------------- L4: loops ----------------
Q('Loops', 'easy', 'out', 'What does this code print? ' + IN, 'for (int i = 0; i < 4; i++)\n    printf("%d ", i);', None,
  [('1 2 3 4 ', 'The loop starts at i = 0.'), ('0 1 2 3 4 ', 'The test is i < 4, so 4 itself is never printed.'), ('0 1 2 ', 'The body runs 4 times (i = 0, 1, 2, 3).')],
  'Start at 0, test i < 4 before every pass. The body runs for 0, 1, 2 and 3.')
Q('Loops', 'easy', 'num', 'How many times does the body of this loop run? ' + IN + '\nfor (int i = 1; i <= 8; i++) { ... }', 'for (int i = 1; i <= 8; i++) { }', '8',
  [], 'i takes 1, 2, ..., 8: that is 8 passes. (With <= and a start of 0 you would get 9.)')
Q('Loops', 'medium', 'out', 'What does this code print? ' + IN, 'int count = 0;\nfor (int i = 0; i < 3; i++);\n{\n    count++;\n}\nprintf("%d\\n", count);', None,
  [('3', 'The semicolon after the for header is an EMPTY body, so the braces are not the loop body.'), ('0', 'The braced block is an ordinary block that runs once after the loop.'), ('4', 'count is only incremented once, in the block after the loop.')],
  'The stray semicolon ends the for statement with an empty body. The braces then run once. This is the "stray semicolon" bug in Lab 4.')
Q('Loops', 'medium', 'out', 'What does this code print? ' + IN, 'int total = 0;\nfor (int i = 1; i <= 4; i++) {\n    if (i == 3)\n        continue;\n    total += i;\n}\nprintf("%d\\n", total);', None,
  [('10', 'continue skips the rest of that pass, so 3 is not added.'), ('3', 'break would stop the loop; continue only skips one pass.'), ('6', 'Only i = 3 is skipped: 1 + 2 + 4.')],
  'continue skips i = 3. The sum is 1 + 2 + 4 = 7.')
Q('Loops', 'medium', 'out', 'What does this code print? ' + IN, 'int total = 0;\nfor (int i = 1; i <= 4; i++) {\n    if (i == 3)\n        break;\n    total += i;\n}\nprintf("%d\\n", total);', None,
  [('7', 'break leaves the loop completely, so i = 4 is never added.'), ('10', 'The loop stops at i = 3.'), ('6', 'i = 3 is not added either, because break happens before total += i.')],
  'break ends the loop at i = 3 before adding. Only 1 + 2 = 3 was added.')
Q('Loops', 'medium', 'out', 'What does this code print? ' + IN, 'int n = 0;\ndo {\n    printf("%d ", n);\n    n++;\n} while (n < 0);', None,
  [('(nothing)', 'A do-while always runs its body at least once.'), ('0 1 ', 'n < 0 is false after the first pass, so the loop stops.'), ('1 ', 'The first value printed is n = 0.')],
  'The test of a do-while comes AFTER the body, so the body runs once even though the condition is false from the start.')
Q('Loops', 'medium', 'out', 'What does this code print? ' + IN, 'for (int i = 1; i <= 3; i++) {\n    for (int j = 1; j <= i; j++)\n        printf("*");\n    printf("\\n");\n}', None,
  [('***\n***\n***', 'The inner loop runs i times, not always 3.'), ('*\n**\n***\n****', 'i only reaches 3, so there are three rows.'), ('***\n**\n*', 'The rows get LONGER because the inner limit is i, which increases.')],
  'Row i prints i stars. This is the nested-loop triangle pattern.')
Q('Loops', 'medium', 'out', 'What does this code print? ' + IN, 'int sum = 0;\nint i = 10;\nwhile (i > 0) {\n    sum += i;\n    i -= 3;\n}\nprintf("%d %d\\n", sum, i);', None,
  [('22 -2', 'Add up i = 10, 7, 4, 1: that is 22, and then i ends as -2. Compare the order of the two values.'), ('30 0', 'i decreases by 3 each time and does not reach exactly 0.'), ('21 -2', 'Do not forget i = 1 is also added (1 > 0).'), ('22 1', 'i is decremented once more after the last pass (1 - 3 = -2).')],
  'Pass values of i: 10, 7, 4, 1. Sum = 22. Then i = -2 stops the loop.')
Q('Loops', 'hard', 'out', 'What does this code print? ' + IN, 'double t;\nint n = 0;\nfor (t = 0.0; t < 1.0; t += 0.25)\n    n++;\nprintf("%d\\n", n);', None,
  [('5', '0.25 is exactly representable in binary, so the loop stops cleanly at t = 1.0.'), ('3', 't takes 0, 0.25, 0.5, 0.75: four values below 1.0.'), ('0', 'The test t < 1.0 is true at the start.')],
  'Because 0.25 is a power of two it is stored exactly, so the loop runs for 0, 0.25, 0.5, 0.75 = 4 passes. With 0.1 the same idea can go wrong; never test floats with != in a loop.')
Q('Loops', 'medium', 'mc', 'Which loop prints the countdown  3 2 1 launch  ?', '',
  'for (int i = 3; i >= 1; i--) printf("%d ", i); printf("launch");',
  [('for (int i = 3; i > 1; i--) printf("%d ", i); printf("launch");', 'The test i > 1 stops before printing 1 (an off-by-one error).'), ('for (int i = 3; i >= 1; i++) printf("%d ", i); printf("launch");', 'i++ counts up, so the loop does not end.'), ('for (int i = 0; i < 3; i++) printf("%d ", i); printf("launch");', 'This counts up from 0 and prints 0 1 2.')],
  'Count down by decrementing and test with >= 1 so that the 1 is included.')
Q('Loops', 'medium', 'num', 'What number does this code print? ' + IN, 'int x = 1;\nfor (int n = 0; n < 5; n++)\n    x = x * 2;\nprintf("%d\\n", x);', None, [],
  'x doubles five times: 1 -> 2 -> 4 -> 8 -> 16 -> 32.')
Q('Loops', 'hard', 'num', 'What number does this code print? ' + IN, 'int y = 0;\nfor (int i = 1; i <= 10; i++) {\n    if (i % 2 == 0) continue;\n    if (i > 7) break;\n    y += i;\n}\nprintf("%d\\n", y);', None, [],
  'Only odd i are added (even ones continue). The loop breaks at i = 9. y = 1 + 3 + 5 + 7 = 16.')

# ---------------- L5: arrays ----------------
Q('Arrays', 'easy', 'out', 'What does this code print? ' + IN, 'int a[5] = {7, 8, 9};\nprintf("%d %d %d\\n", a[2], a[3], a[4]);', None,
  [('9 garbage garbage', 'Elements without an initialiser in a partial initialiser list are set to 0, not left as garbage.'), ('8 9 0', 'a[2] is the THIRD element (indices start at 0).'), ('7 8 9', 'a[0], a[1], a[2] hold 7, 8, 9.')],
  'Missing initialisers become 0. a[2] is 9, a[3] and a[4] are 0.')
Q('Arrays', 'easy', 'num', 'What number does this code print? ' + IN, 'double t[] = {0.1, 0.2, 0.5, 0.9};\nprintf("%d\\n", (int)(sizeof(t) / sizeof(t[0])));', None, [],
  'sizeof(t) is the total bytes (4 doubles = 32). Dividing by sizeof(t[0]) (8) gives the number of elements: 4.')
Q('Arrays', 'medium', 'tf', 'True or false: for the declaration int v[5]; the valid indices are 1 to 5.', '', 'False',
  [], 'False. C arrays are indexed from 0, so the valid indices are 0 to 4. v[5] is out of bounds.')
Q('Arrays', 'medium', 'mc', 'What happens when a C program reads resistors[5] from an array declared int resistors[5]?', '',
  'It is undefined behaviour: C does not check bounds, so it reads whatever lies after the array.',
  [('The compiler always stops with an error', 'C does not check array bounds at compile time or at run time (in the usual case).'), ('It returns 0 safely', 'The value is unpredictable; it may even look like 0 and still be a bug.'), ('The array grows to hold a sixth element', 'C arrays have a fixed size.')],
  'This was the "last year\'s trial question" slide in Lecture 5: use i < N, not i <= N.')
Q('Arrays', 'medium', 'out', 'What does this code print? ' + IN, 'int v[6] = {4, 8, 15, 16, 23, 42};\nint max = v[0];\nfor (int i = 1; i < 6; i++)\n    if (v[i] > max) max = v[i];\nprintf("%d\\n", max);', None,
  [('4', '4 is the starting guess; the loop replaces it with larger values.'), ('15', 'The loop continues to the end of the array.'), ('6', 'That is the number of elements, not the maximum value.')],
  'Start max at v[0] (never at 0 for data that may be negative) and update whenever a bigger element is found.')
Q('Arrays', 'medium', 'out', 'What does this code print? ' + IN, 'int a[4] = {1, 2, 3, 4};\nint sum = 0;\nfor (int i = 0; i < 4; i += 2)\n    sum += a[i];\nprintf("%d\\n", sum);', None,
  [('10', 'i increases by 2 so only every second element is used.'), ('6', 'Indices 0 and 2 are used: a[0] + a[2].'), ('4', 'a[0] + a[2] = 1 + 3.')],
  'i takes 0 and 2, so sum = a[0] + a[2] = 1 + 3 = 4.')
Q('Arrays', 'hard', 'out', 'What does this code print? ' + IN, 'int a[6] = {4, 8, 15};\nint head = 2;\nfor (int k = 0; k < 4; k++) {\n    head = (head + 1) % 4;\n    printf("%d ", head);\n}', None,
  [('3 4 5 6 ', 'The % 4 wraps the index back to 0.'), ('3 0 1 2', 'There are no commas, and each value is followed by a space; compare the exact output.'), ('2 3 0 1 ', 'head is incremented BEFORE it is printed, so the first value is 3.')],
  'This is the ring-buffer index from Lecture 5: head = (head + 1) % N wraps 3 -> 0.')
Q('Arrays', 'hard', 'mc', 'Which statement about arrays in C is TRUE?', '',
  'A local array declared without an initialiser contains garbage values.',
  [('Two arrays a and b can be copied with a = b;', 'Arrays cannot be assigned; copy element by element.'), ('if (a == b) compares the contents of two arrays', 'It compares their addresses, not their contents.'), ('An array automatically knows its own length at run time', 'There is no stored length; pass it separately or use sizeof in the same scope.')],
  'See the "What you cannot do with arrays" slide in Lecture 5. Always initialise: double v[N] = {0};')
Q('Arrays', 'medium', 'out', 'What does this code print? ' + IN, 'int m[2][3] = {{1, 2, 3}, {4, 5, 6}};\nprintf("%d %d\\n", m[1][0], m[0][2]);', None,
  [('2 4', 'The first index is the ROW and the second is the column.'), ('1 6', 'm[1][0] is row 1, column 0.'), ('4 6', 'm[0][2] is row 0, column 2.')],
  'm[row][col]. Row 1 is {4,5,6} so m[1][0] = 4. Row 0 is {1,2,3} so m[0][2] = 3.')

# ---------------- L6: functions ----------------
Q('Functions', 'easy', 'out', 'What does this code print?', '#include <stdio.h>\nvoid bump(int x) { x = x + 1; }\nint main(void) {\n    int a = 5;\n    bump(a);\n    printf("%d\\n", a);\n    return 0;\n}', None,
  [('6', 'The function changes its own copy only: C passes arguments by value.'), ('0', 'a keeps its original value.'), ('1', 'a is 5 and is never changed by the call.')],
  'Call by value: bump receives a copy of a. Changing x does not change a.')
Q('Functions', 'medium', 'out', 'What does this code print?', '#include <stdio.h>\nint add(int a, int b) { return a + b; }\nint main(void) {\n    printf("%d\\n", add(add(1, 2), add(3, 4)));\n    return 0;\n}', None,
  [('3', 'That is only add(1, 2); the outer call adds the two results.'), ('7', 'That is only add(3, 4).'), ('10 ', 'Compare with the computed answer; there is no extra space.')],
  'Inner calls first: add(1,2) = 3 and add(3,4) = 7. Then add(3, 7) = 10.')
Q('Functions', 'medium', 'out', 'What does this code print?', '#include <stdio.h>\nint counter(void) {\n    static int n = 0;\n    n++;\n    return n;\n}\nint main(void) {\n    counter();\n    counter();\n    counter();\n    printf("%d\\n", counter());\n    return 0;\n}', None,
  [('1', 'A static local is initialised only ONCE and keeps its value between calls.'), ('3', 'The fourth call increments the value held after three calls.'), ('0', 'The counter was incremented by every call.')],
  'static makes n live for the whole program. It increments on each call: 1, 2, 3, 4.')
Q('Functions', 'medium', 'out', 'What does this code print?', '#include <stdio.h>\nint x = 10;\nvoid f(void) {\n    int x = 3;\n    x++;\n}\nint main(void) {\n    f();\n    printf("%d\\n", x);\n    return 0;\n}', None,
  [('4', 'The x inside f is a different, local variable that shadows the global one.'), ('11', 'f changes its LOCAL x, not the global.'), ('3', 'main prints the global x.')],
  'The local x in f shadows the global x. main prints the global, which is unchanged: 10.')
Q('Functions', 'hard', 'out', 'What does this code print?', '#include <stdio.h>\nint f(int n) {\n    if (n <= 1) return 1;\n    return n * f(n - 1);\n}\nint main(void) {\n    printf("%d\\n", f(5));\n    return 0;\n}', None,
  [('15', 'This multiplies, it does not add: 5 * 4 * 3 * 2 * 1.'), ('24', 'f(5) = 5 * f(4); f(4) is 24, so the result is 120.'), ('5', 'The recursion continues down to n = 1.')],
  'f is the factorial function: 5! = 120.')
Q('Functions', 'medium', 'mc', 'Why is a function prototype placed above main()?', '',
  'It tells the compiler the function\'s name, return type and parameter types so calls can be checked.',
  [('It makes the function run faster', 'A prototype does not affect speed.'), ('It runs the function before main starts', 'Functions run only when called.'), ('It allocates memory for the return value', 'It is only a declaration; no memory is reserved by it.')],
  'This was Quiz 6. Without a prototype a call before the definition is an error in modern GCC.')
Q('Functions', 'hard', 'out', 'What does this code print on a 64-bit PC?', '#include <stdio.h>\nint length(double v[]) {\n    return (int)(sizeof(v) / sizeof(v[0]));\n}\nint main(void) {\n    double r[10] = {0};\n    printf("%d\\n", length(r));\n    return 0;\n}', None,
  [('10', 'Inside the function v is really a pointer, so sizeof(v) is the pointer size.'), ('80', 'That would be sizeof(r) inside main.'), ('0', 'The pointer size is 8 and so is sizeof(v[0]).')],
  'Array parameters decay to pointers. 8 / 8 = 1. Pass the length as an extra parameter (Lab 6 Task 2).')
Q('Functions', 'medium', 'tf', 'True or false: a function declared double f(double x) may reach its closing brace without a return statement and the caller always receives 0.0.', '', 'False',
  [], 'False. The value is undefined; -Wall warns "control reaches end of non-void function".')
Q('Functions', 'medium', 'mc', 'Why do embedded coding standards such as MISRA C forbid recursion?', '',
  'Each call uses stack memory, and a small microcontroller can run out without any warning.',
  [('The C standard does not allow recursion', 'Recursion is legal C.'), ('Recursive functions cannot return values', 'They can and often do.'), ('A recursive function is always ten times slower', 'Speed is not the reason; stack use is.')],
  'Microcontrollers may have only a few kilobytes of stack.')

# ---------------- L7: pointers ----------------
Q('Pointers', 'easy', 'out', 'What does this code print? ' + IN, 'int x = 5;\nint *p = &x;\n*p = 8;\nprintf("%d\\n", x);', None,
  [('5', '*p = 8 writes through the pointer into x itself.'), ('The address of x', '%d prints the int value stored in x, not an address.'), ('0', 'x was assigned 5, then changed to 8.')],
  'p holds the address of x, so *p = 8 changes x.')
Q('Pointers', 'medium', 'out', 'What does this code print? ' + IN, 'int a = 2, b = 5;\nint *p = &a;\n*p = *p * 3;\np = &b;\n*p = *p + 1;\nprintf("%d %d\\n", a, b);', None,
  [('2 5', 'Both assignments go through p, so both variables change.'), ('6 5', 'After p = &b, the next write changes b.'), ('3 6', '*p * 3 with *p = 2 is 6.')],
  'First p points at a: a = 2 * 3 = 6. Then p moves to b: b = 5 + 1 = 6.')
Q('Pointers', 'medium', 'out', 'What does this code print?', '#include <stdio.h>\nvoid swap(int *a, int *b) {\n    int t = *a;\n    *a = *b;\n    *b = t;\n}\nint main(void) {\n    int x = 1, y = 2;\n    swap(&x, &y);\n    printf("%d %d\\n", x, y);\n    return 0;\n}', None,
  [('1 2', 'The addresses are passed, so the caller\'s variables are exchanged.'), ('2 2', 'The temporary variable keeps the old value of x.'), ('1 1', 'b receives the saved original *a.')],
  'Passing &x and &y lets swap modify the caller\'s variables.')
Q('Pointers', 'medium', 'out', 'What does this code print? ' + IN, 'int v[4] = {10, 20, 30, 40};\nint *p = v;\nprintf("%d %d\\n", *(p + 2), *p + 2);', None,
  [('30 30', '*p + 2 is (*p) + 2, which adds 2 to the VALUE 10.'), ('12 30', 'The values are in the wrong order: *(p + 2) = v[2] = 30 comes first, and *p + 2 = 12 second.'), ('20 12', 'p + 2 moves two ELEMENTS, giving v[2].')],
  '*(p + 2) is v[2] = 30. *p + 2 has higher precedence on the dereference: (*p) + 2 = 12.')
Q('Pointers', 'medium', 'num', 'On a typical PC a double is 8 bytes. If &v[0] of a double array is 0x2000, the address of v[3] is 0x2000 + how many bytes? (decimal)', '', '24', [],
  'Pointer arithmetic moves by whole elements: 3 elements * 8 bytes = 24 bytes (0x2018).')
Q('Pointers', 'medium', 'mc', 'After the declaration int *p; what does p hold before it is assigned?', '',
  'An indeterminate (garbage) address, so using *p is undefined behaviour.',
  [('The value 0 (NULL) automatically', 'Local pointers are not set to NULL automatically.'), ('The value of the last int variable declared', 'Nothing links p to any variable.'), ('Nothing; it cannot be used at all', 'It can be used once it is given an address.')],
  'Always initialise pointers: to an address, or to NULL.')
Q('Pointers', 'medium', 'tf', 'True or false: scanf("%d", &n) needs the & because scanf must change n, so it needs the address of n.', '', 'True',
  [], 'True. Without & scanf receives the value of n and treats it as an address.')
Q('Pointers', 'hard', 'out', 'What does this code print?', '#include <stdio.h>\n#include <stdint.h>\nvoid gpio_toggle(uint8_t *port, int pin) { *port ^= (uint8_t)(1u << pin); }\nint main(void) {\n    uint8_t a = 0xF0, b = 0x00;\n    gpio_toggle(&a, 7);\n    gpio_toggle(&b, 7);\n    gpio_toggle(&b, 0);\n    printf("0x%02X 0x%02X\\n", (unsigned)a, (unsigned)b);\n    return 0;\n}', None,
  [('0xF0 0x00', 'Each toggle flips the chosen bit in the port that was passed.'), ('0x70 0x80', 'b is toggled twice: bits 7 and 0 are both set.'), ('0x70 0x01', 'b has both bit 7 and bit 0 set.')],
  'a = 0xF0 with bit 7 toggled becomes 0x70. b becomes 0x80 then 0x81.')
Q('Pointers', 'hard', 'mc', 'Why is a pointer to a hardware status register declared volatile?', '',
  'The hardware can change the value at any time, so the compiler must read it again every time.',
  [('It stops the program writing to the register', 'That is const, not volatile.'), ('It is required for any pointer to work', 'Normal pointers do not need volatile.'), ('It makes the register read faster', 'volatile prevents optimisations; it never speeds anything up.')],
  'Without volatile an optimising compiler may cache the register value and loop forever waiting for a ready bit.')
