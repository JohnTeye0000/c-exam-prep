# Coding questions. Expected outputs come from an independent Python oracle (or hand-written literal),
# and the build script asserts that the C reference solution reproduces them exactly.
import math
C = []

def T(inp='', exp=None, hidden=False, harness=None):
    return dict(input=inp, expected=exp, hidden=hidden, harness=harness)

def add(**k):
    k.setdefault('constraints', '')
    k.setdefault('alt', None)
    k.setdefault('harness', None)
    k.setdefault('oracle', None)
    C.append(k)

def toks(s): return s.split()

def ema_oracle(i):
    t = i.split(); a = float(t[0]); n = int(t[1]); xs = list(map(float, t[2:2 + n]))
    y = 0.0; lines = []
    for k, x in enumerate(xs):
        y = y + a * (x - y)
        lines.append('%2d  %5.2f  %5.3f' % (k, x, y))
    return '\n'.join(lines)

def charger_oracle(i):
    v = int(i); s = 0; step = 0; lines = []; names = ['IDLE', 'CHARGING', 'FULL']
    while s != 2:
        step += 1
        if s == 0:
            s = 1 if v < 4200 else 2
        elif s == 1:
            v += 50
            if v >= 4200: s = 2
        lines.append('step %2d  v = %d mV  %s' % (step, v, names[s]))
    return '\n'.join(lines)


# =============================== LEVEL 1: FOUNDATION ===============================
add(id='L1-01', level=1, title='Component table with tabs', topic='printf & escape sequences', lec='Lecture 1', basis='Pattern of Lab 1 Task 4 (table with \\t and a Windows path)',
 statement='Print a small component table. Use \\t (tab) between the columns and print the Windows path with every backslash escaped.',
 inp='No input.',
 out='Exactly these lines (a tab character separates the columns):\nPart<TAB>Value<TAB>Use\nResistor<TAB>220 ohm<TAB>LED limit\nLED<TAB>Red<TAB>Indicator\nSaved at: C:\\labs\\parts.txt',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    /* your code here */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    printf("Part\\tValue\\tUse\\n");\n    printf("Resistor\\t220 ohm\\tLED limit\\n");\n    printf("LED\\tRed\\tIndicator\\n");\n    printf("Saved at: C:\\\\labs\\\\parts.txt\\n");\n    return 0;\n}\n',
 tests=[T('', 'Part\tValue\tUse\nResistor\t220 ohm\tLED limit\nLED\tRed\tIndicator\nSaved at: C:\\labs\\parts.txt')],
 explain='Each row is one printf. \\t inserts a tab and \\n ends the line. A backslash inside a C string must be written as \\\\ because a single backslash starts an escape sequence.',
 steps=['Include <stdio.h> so printf is declared.', 'Print each row with \\t between the cells and \\n at the end.', 'In the last line write each path backslash as \\\\ in the source.'],
 concepts=['printf', 'escape sequences \\t \\n \\\\', 'string literals'],
 mistakes=['Forgetting \\n so rows run together.', 'Writing C:\\labs\\parts.txt with single backslashes (\\l and \\p are not valid escapes).', 'Typing spaces instead of a real \\t.'])

add(id='L1-02', level=1, title='Ohm\'s law calculator', topic='Input/output & arithmetic', lec='Lecture 2', basis='Pattern of Lab 2 Task 1 (current in mA and power in mW)',
 statement='Read a voltage V (volts) and a resistance R (ohms). Calculate the current in milliamps and the power in milliwatts, and print both with 2 decimal places.',
 inp='Two real numbers: V then R (R > 0).', out='I = <current> mA\nP = <power> mW',
 constraints='I = V / R * 1000   P = V * V / R * 1000',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    double v = 0.0, r = 0.0;\n    /* read v and r, then print I and P */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    double v = 0.0, r = 0.0;\n    scanf("%lf %lf", &v, &r);\n    double current_ma = (v / r) * 1000.0;\n    double power_mw = (v * v / r) * 1000.0;\n    printf("I = %.2f mA\\n", current_ma);\n    printf("P = %.2f mW\\n", power_mw);\n    return 0;\n}\n',
 tests=[T('5 220', 'I = 22.73 mA\nP = 113.64 mW'), T('3.3 1000', 'I = 3.30 mA\nP = 10.89 mW'), T('12 4700', None, True), T('0.5 2.2', None, True), T('230 100', None, True)],
 oracle=lambda i: (lambda v, r: 'I = %.2f mA\nP = %.2f mW' % (v / r * 1000.0, v * v / r * 1000.0))(*map(float, i.split())),
 explain='Read two doubles with %lf (note: scanf needs %lf for double, printf uses %f). Multiply by 1000 to convert amps to milliamps and watts to milliwatts.',
 steps=['Declare v and r as double.', 'scanf("%lf %lf", &v, &r) - the & gives scanf the address to write into.', 'Compute the current and the power with real (double) arithmetic.', 'Print with %.2f.'],
 concepts=['scanf with %lf and &', 'double arithmetic', '%.2f'],
 mistakes=['Using %f in scanf for a double (needs %lf).', 'Forgetting & before the variables in scanf.', 'Using int variables so the fraction is lost.'])

add(id='L1-03', level=1, title='Fix the printf warnings', topic='printf format specifiers', lec='Lecture 1', basis='Reconstructed from your Lab 1 challenge solution (the buggy original file was not available)',
 statement='This program builds but prints wrong values. Two lines produce compiler warnings (wrong format specifiers) and one has no warning at all (a logic error: the label says V x I). Fix the program so that it prints exactly the output below.',
 inp='No input.', out='Supply voltage : 3.3 V\nLED current    : 20 mA\nPower (V x I)  : 0.066 W',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    printf("Supply voltage : %d V\\n", 3.3);\n    printf("LED current    : %f mA\\n", 20);\n    printf("Power (V x I)  : %.3f W\\n", 3.3 / 0.020);\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    printf("Supply voltage : %.1f V\\n", 3.3);\n    printf("LED current    : %d mA\\n", 20);\n    printf("Power (V x I)  : %.3f W\\n", 3.3 * 0.020);\n    return 0;\n}\n',
 tests=[T('', 'Supply voltage : 3.3 V\nLED current    : 20 mA\nPower (V x I)  : 0.066 W')],
 explain='%d expects an int but 3.3 is a double, and %f expects a double but 20 is an int: printf reads the bytes wrongly. The third line divides instead of multiplying: power = V x I.',
 steps=['Line 1: use %.1f for the double 3.3.', 'Line 2: use %d for the int 20.', 'Line 3: change / to * (3.3 * 0.020 = 0.066).'],
 concepts=['format specifier must match the argument type', 'warnings (-Wall)', 'logic errors compile without warnings'],
 mistakes=['Fixing only the warnings and forgetting the logic error.', 'Casting the argument instead of correcting the specifier.'])

add(id='L1-04', level=1, title='Celsius to Fahrenheit', topic='Integer vs real division', lec='Lecture 2', basis='Pattern of the "old 9/5 bug" (Lecture 2 and Lab 7 Task 2)',
 statement='Read a whole-number temperature in degrees Celsius and print the temperature in Fahrenheit with one decimal place. F = C x 9/5 + 32.',
 inp='One integer C.', out='<C> C = <F> F   (F with 1 decimal)', constraints='-100 <= C <= 1000. Beware: 9 / 5 is 1 in C.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    int c = 0;\n    /* read c and print the result */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    int c = 0;\n    scanf("%d", &c);\n    double f = c * 9.0 / 5.0 + 32.0;\n    printf("%d C = %.1f F\\n", c, f);\n    return 0;\n}\n',
 alt='double f = (9.0 / 5.0) * c + 32;   /* or: (double)c * 9 / 5 + 32 */',
 tests=[T('100', '100 C = 212.0 F'), T('37', '37 C = 98.6 F'), T('-40', None, True), T('0', None, True), T('25', None, True), T('-273', None, True)],
 oracle=lambda i: '%d C = %.1f F' % (int(i), int(i) * 9.0 / 5.0 + 32.0),
 explain='If you write 9 / 5 both operands are int and the answer is 1. Make at least one operand a double (9.0) so the division keeps its fraction, and multiply before you divide.',
 steps=['Read c as an int.', 'Compute f with 9.0 / 5.0 or c * 9.0 / 5.0.', 'Print both with %d and %.1f.'],
 concepts=['integer division', 'implicit conversion to double', 'order of evaluation'],
 mistakes=['f = 9 / 5 * c + 32 (the 9 / 5 is 1).', 'Storing the result in an int.'])

add(id='L1-05', level=1, title='ADC count to millivolts (integers only)', topic='Integer arithmetic & overflow', lec='Lecture 2', basis='Pattern of Lab 2 Task 2b (millivolts column using uint32_t)',
 statement='A 12-bit ADC (counts 0 to 4095) uses a 3300 mV reference. Read a count and print the voltage in whole millivolts using INTEGER arithmetic only (no double). Use uint32_t so the multiplication cannot overflow.',
 inp='One integer count (0..4095).', out='mV = <millivolts>', constraints='mV = count * 3300 / 4095, truncated.',
 starter='#include <stdio.h>\n#include <stdint.h>\n\nint main(void)\n{\n    unsigned count = 0;\n    /* read count, compute mV with uint32_t, print */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n#include <stdint.h>\n\nint main(void)\n{\n    unsigned count = 0;\n    scanf("%u", &count);\n    uint32_t mv = (uint32_t)count * 3300u / 4095u;\n    printf("mV = %lu\\n", (unsigned long)mv);\n    return 0;\n}\n',
 tests=[T('2048', 'mV = 1650'), T('4095', 'mV = 3300'), T('0', None, True), T('1', None, True), T('1024', None, True), T('3000', None, True)],
 oracle=lambda i: 'mV = %d' % (int(i) * 3300 // 4095),
 explain='Multiply first, then divide. count * 3300 needs up to 24 bits, so use a 32-bit type. If you divide first (count / 4095 * 3300) the fraction is lost and nearly every answer becomes 0.',
 steps=['Read the count into an unsigned.', 'Cast to uint32_t BEFORE multiplying.', 'Divide by 4095 last (integer division truncates).'],
 concepts=['uint32_t', 'multiply before divide', 'integer truncation'],
 mistakes=['count / 4095 * 3300 -> almost always 0.', 'Using a 16-bit type so count * 3300 overflows.'])

add(id='L1-06', level=1, title='Sign and parity', topic='if / else if', lec='Lecture 3', basis='Pattern of Lecture 3 decision exercises',
 statement='Read an integer and print whether it is NEGATIVE, ZERO or POSITIVE, and whether it is EVEN or ODD.',
 inp='One integer n.', out='<n> is <SIGN> and <PARITY>', constraints='Zero is EVEN. Negative odd numbers such as -3 must be reported as ODD.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    int n = 0;\n    scanf("%d", &n);\n    /* print the result */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    int n = 0;\n    scanf("%d", &n);\n    const char *sign = (n < 0) ? "NEGATIVE" : (n == 0) ? "ZERO" : "POSITIVE";\n    const char *par = (n % 2 == 0) ? "EVEN" : "ODD";\n    printf("%d is %s and %s\\n", n, sign, par);\n    return 0;\n}\n',
 tests=[T('7', '7 is POSITIVE and ODD'), T('-3', '-3 is NEGATIVE and ODD'), T('0', '0 is ZERO and EVEN', True), T('-10', '-10 is NEGATIVE and EVEN', True), T('100', '100 is POSITIVE and EVEN', True), T('-1', '-1 is NEGATIVE and ODD', True)],
 explain='Use a chain of if / else if for the sign. For parity test n % 2 == 0; do NOT test n % 2 == 1, because in C -3 % 2 is -1.',
 steps=['Decide the sign with if (n < 0) ... else if (n == 0) ... else ...', 'Decide the parity with n % 2 == 0 (even) otherwise odd.', 'Print both words on one line.'],
 concepts=['relational operators', 'if / else if / else', '% on negative numbers'],
 mistakes=['Testing n % 2 == 1 (fails for negative odd numbers).', 'Using = instead of ==.'],
 alt='if / else statements instead of the ?: operator.')

add(id='L1-07', level=1, title='Seconds to H:MM:SS', topic='Integer division and remainder', lec='Lecture 2', basis='Pattern of arithmetic exercises (/ and %)',
 statement='Read a number of seconds and print it as hours:minutes:seconds. Minutes and seconds use two digits.',
 inp='One integer s (0 <= s <= 359999).', out='H:MM:SS', constraints='Hours are not padded.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    int s = 0;\n    scanf("%d", &s);\n    /* compute h, m, sec and print */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    int s = 0;\n    scanf("%d", &s);\n    int h = s / 3600;\n    int m = (s % 3600) / 60;\n    int sec = s % 60;\n    printf("%d:%02d:%02d\\n", h, m, sec);\n    return 0;\n}\n',
 tests=[T('3725', '1:02:05'), T('59', '0:00:59'), T('3600', '1:00:00', True), T('86399', '23:59:59', True), T('0', '0:00:00', True), T('359999', '99:59:59', True)],
 explain='Whole hours are s / 3600. What is left after removing the hours is s % 3600, and dividing that by 60 gives the minutes. The seconds are s % 60. %02d pads with a leading zero.',
 steps=['h = s / 3600', 'm = (s % 3600) / 60', 'sec = s % 60', 'printf("%d:%02d:%02d\\n", h, m, sec)'],
 concepts=['integer / and %', '%02d zero padding'], mistakes=['Printing 5 instead of 05 (missing %02d).', 'Forgetting the % 3600 before dividing by 60.'])

add(id='L1-08', level=1, title='Battery monitor', topic='if / else if chain', lec='Lecture 3', basis='Pattern of Lab 3 Task 1 (battery monitor)',
 statement='Read a cell voltage (volts) and a charger flag (0 or 1). Print the battery state: EMPTY if v < 3.0, LOW if v < 3.6, OK if v <= 4.2, otherwise OVERCHARGED. If the charger flag is 1 print a second line "Charger connected".',
 inp='A real number v and an integer flag.', out='<STATE>\n[Charger connected]', constraints='Boundaries matter: 3.0 is LOW, 3.6 is OK, 4.2 is OK.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    double v = 0.0;\n    int charger = 0;\n    scanf("%lf %d", &v, &charger);\n    /* your code */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    double v = 0.0;\n    int charger = 0;\n    scanf("%lf %d", &v, &charger);\n    if (v < 3.0) {\n        printf("EMPTY\\n");\n    } else if (v < 3.6) {\n        printf("LOW\\n");\n    } else if (v <= 4.2) {\n        printf("OK\\n");\n    } else {\n        printf("OVERCHARGED\\n");\n    }\n    if (charger == 1) {\n        printf("Charger connected\\n");\n    }\n    return 0;\n}\n',
 tests=[T('3.2 0', 'LOW'), T('2.9 1', 'EMPTY\nCharger connected'), T('3.6 0', 'OK', True), T('4.2 1', 'OK\nCharger connected', True), T('4.21 0', 'OVERCHARGED', True), T('3.0 0', 'LOW', True), T('3.59 1', 'LOW\nCharger connected', True)],
 explain='An else-if chain stops at the first true branch, so each test only needs the upper limit. The charger test is a separate if because it is independent of the voltage state.',
 steps=['Test v < 3.0, then v < 3.6, then v <= 4.2, else overcharged.', 'After the chain, a separate if (charger == 1) prints the extra line.'],
 concepts=['else-if chain', 'boundary values', '== versus ='], mistakes=['Using < where <= is required at 4.2.', 'Making the charger check part of the else chain.'])

# =============================== LEVEL 2: INTERMEDIATE ===============================
add(id='L2-01', level=2, title='Port register: set, clear, toggle, test', topic='Bitwise operators', lec='Lecture 3', basis='Pattern of Lab 3 Task 2 (steps on a simulated output port)',
 statement='Read the value of an 8-bit port (0..255, decimal) and a pin number (0..7). Print the port after SETTING the pin, after CLEARING the pin and after TOGGLING the pin (each starting from the original value), then say whether the pin was originally ON or OFF.',
 inp='Two integers: port pin.', out='set    : 0x<HH>\nclear  : 0x<HH>\ntoggle : 0x<HH>\nbit <pin> is ON|OFF', constraints='Two uppercase hex digits (%02X).',
 starter='#include <stdio.h>\n#include <stdint.h>\n\nint main(void)\n{\n    unsigned p = 0, pin = 0;\n    scanf("%u %u", &p, &pin);\n    uint8_t port = (uint8_t)p;\n    /* print the four lines */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n#include <stdint.h>\n\nint main(void)\n{\n    unsigned p = 0, pin = 0;\n    scanf("%u %u", &p, &pin);\n    uint8_t port = (uint8_t)p;\n    uint8_t mask = (uint8_t)(1u << pin);\n    printf("set    : 0x%02X\\n", (unsigned)(uint8_t)(port | mask));\n    printf("clear  : 0x%02X\\n", (unsigned)(uint8_t)(port & ~mask));\n    printf("toggle : 0x%02X\\n", (unsigned)(uint8_t)(port ^ mask));\n    printf("bit %u is %s\\n", pin, (port & mask) ? "ON" : "OFF");\n    return 0;\n}\n',
 tests=[T('129 3', 'set    : 0x89\nclear  : 0x81\ntoggle : 0x89\nbit 3 is OFF'), T('137 3', 'set    : 0x89\nclear  : 0x81\ntoggle : 0x81\nbit 3 is ON'), T('0 7', None, True), T('255 0', None, True), T('16 4', None, True), T('170 1', None, True)],
 oracle=lambda i: (lambda p, n: 'set    : 0x%02X\nclear  : 0x%02X\ntoggle : 0x%02X\nbit %d is %s' % (p | (1 << n), p & ~(1 << n) & 255, p ^ (1 << n), n, 'ON' if p >> n & 1 else 'OFF'))(*map(int, i.split())),
 explain='Build one mask with 1u << pin. Set: |. Clear: & with the inverted mask. Toggle: ^. Test: & mask and check for non-zero. Cast the result back to uint8_t before printing so ~ does not leave extra high bits.',
 steps=['mask = 1u << pin', 'set = port | mask', 'clear = port & ~mask (cast to uint8_t)', 'toggle = port ^ mask', 'ON if (port & mask) != 0'],
 concepts=['1u << n masks', '|= &= ~ ^=', 'testing a bit'], mistakes=['Clearing with port & mask (keeps only that bit).', 'Using && instead of &.', 'Forgetting that ~mask is an int with 32 bits.'])

add(id='L2-02', level=2, title='Decode a status register', topic='Bit fields (shift and mask)', lec='Lecture 3', basis='Pattern of Lab 3 Task 3 (decode TS-100 status 0xB7)',
 statement='A sensor status byte has this layout: bit7 BUSY, bit6 OVR, bits5-4 GAIN (2 bits), bit2 DRDY, bit1 ERR, bit0 PWR (bit3 unused). Read the status as a decimal number, print every field, then print ONE message: "sensor fault" if ERR is 1; otherwise "not ready" if BUSY is 1 or DRDY is 0; otherwise "read data".',
 inp='One integer 0..255.', out='BUSY = b\nOVR  = o\nGAIN = g\nDRDY = d\nERR  = e\nPWR  = p\n<message>',
 starter='#include <stdio.h>\n#include <stdint.h>\n\nint main(void)\n{\n    unsigned s = 0;\n    scanf("%u", &s);\n    uint8_t status = (uint8_t)s;\n    /* decode and print */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n#include <stdint.h>\n\nint main(void)\n{\n    unsigned s = 0;\n    scanf("%u", &s);\n    uint8_t status = (uint8_t)s;\n    unsigned busy = (status >> 7) & 1u;\n    unsigned ovr  = (status >> 6) & 1u;\n    unsigned gain = (status >> 4) & 3u;\n    unsigned drdy = (status >> 2) & 1u;\n    unsigned err  = (status >> 1) & 1u;\n    unsigned pwr  = status & 1u;\n    printf("BUSY = %u\\n", busy);\n    printf("OVR  = %u\\n", ovr);\n    printf("GAIN = %u\\n", gain);\n    printf("DRDY = %u\\n", drdy);\n    printf("ERR  = %u\\n", err);\n    printf("PWR  = %u\\n", pwr);\n    if (err == 1) {\n        printf("sensor fault\\n");\n    } else if (busy == 1 || drdy == 0) {\n        printf("not ready\\n");\n    } else {\n        printf("read data\\n");\n    }\n    return 0;\n}\n',
 tests=[T('183', 'BUSY = 1\nOVR  = 0\nGAIN = 3\nDRDY = 1\nERR  = 1\nPWR  = 1\nsensor fault'), T('53', 'BUSY = 0\nOVR  = 0\nGAIN = 3\nDRDY = 1\nERR  = 0\nPWR  = 1\nread data'), T('0', None, True), T('128', None, True), T('4', None, True), T('255', None, True), T('36', None, True)],
 oracle=lambda i: (lambda s: 'BUSY = %d\nOVR  = %d\nGAIN = %d\nDRDY = %d\nERR  = %d\nPWR  = %d\n%s' % (s >> 7 & 1, s >> 6 & 1, s >> 4 & 3, s >> 2 & 1, s >> 1 & 1, s & 1, 'sensor fault' if s >> 1 & 1 else ('not ready' if (s >> 7 & 1) or not (s >> 2 & 1) else 'read data')))(int(i)),
 explain='To read a field: shift it down to bit 0, then mask to its width. A 1-bit field uses & 1; the 2-bit gain field uses & 3 (binary 11). The message logic checks the most serious condition first.',
 steps=['field = (status >> position) & mask', 'Use mask 1 for single bits and 3 for the two gain bits.', 'Check ERR first, then BUSY / DRDY, else read data.'],
 concepts=['shift and mask', 'multi-bit fields', 'priority of conditions'], mistakes=['Forgetting & 3 so gain shows the higher bits too.', 'Shifting the wrong amount (off by one).'])

add(id='L2-03', level=2, title='Print a byte in binary', topic='Bitwise operators with loops', lec='Lecture 3 / 4', basis='Pattern of Lab 3 challenge (binary using shifts and masks only)',
 statement='Read a number 0..255 and print its 8 binary digits, most significant bit first, using only shifts and masks (no arrays, no library functions).',
 inp='One integer.', out='Eight characters, each 0 or 1.', starter='#include <stdio.h>\n\nint main(void)\n{\n    unsigned v = 0;\n    scanf("%u", &v);\n    /* print 8 bits */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    unsigned v = 0;\n    scanf("%u", &v);\n    for (int i = 7; i >= 0; i--) {\n        printf("%u", (v >> i) & 1u);\n    }\n    printf("\\n");\n    return 0;\n}\n',
 tests=[T('139', '10001011'), T('0', '00000000'), T('255', '11111111', True), T('1', '00000001', True), T('128', '10000000', True), T('90', '01011010', True)],
 oracle=lambda i: format(int(i), '08b'),
 explain='Count i from 7 down to 0. (v >> i) & 1 isolates bit i. Printing from the highest bit to the lowest gives the usual left-to-right binary.',
 steps=['for i = 7 down to 0', 'bit = (v >> i) & 1', 'print the bit with no space', 'print a final newline'],
 concepts=['countdown loop', 'shift and mask'], mistakes=['Counting upwards (prints the number reversed).', 'Printing the bit with %d but forgetting the loop bound 7.'])

add(id='L2-04', level=2, title='RC charging table', topic='for loop with math.h', lec='Lecture 4', basis='Pattern of Lab 4 Task 1 (RC charging table)',
 statement='A capacitor charges through a resistor from a 5 V supply: Vc = 5 * (1 - exp(-t / tau)) with tau = R * C. Read R (ohms) and C (microfarads). Print a table for t = 0.0, 0.5, 1.0 ... 5.0 seconds and finally the value of tau.',
 inp='Two real numbers: R (ohm) and C (uF).', out='Header line "  t (s)   Vc (V)"; then 11 rows printed with "%7.1f   %6.3f"; then "tau = %.2f s".',
 constraints='tau = R * C * 1e-6 (convert uF to F). Link with the maths library (done for you).',
 starter='#include <stdio.h>\n#include <math.h>\n\nint main(void)\n{\n    double r = 0.0, c_uf = 0.0;\n    scanf("%lf %lf", &r, &c_uf);\n    /* tau, header, loop, final line */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n#include <math.h>\n\nint main(void)\n{\n    double r = 0.0, c_uf = 0.0;\n    scanf("%lf %lf", &r, &c_uf);\n    double tau = r * c_uf * 1e-6;\n    printf("  t (s)   Vc (V)\\n");\n    for (int i = 0; i <= 10; i++) {\n        double t = i * 0.5;\n        double vc = 5.0 * (1.0 - exp(-t / tau));\n        printf("%7.1f   %6.3f\\n", t, vc);\n    }\n    printf("tau = %.2f s\\n", tau);\n    return 0;\n}\n',
 tests=[T('10000 100'), T('4700 220', None, True), T('1000 1000', None, True), T('22000 47', None, True)],
 oracle=lambda i: (lambda r, c: '  t (s)   Vc (V)\n' + ''.join('%7.1f   %6.3f\n' % (k * 0.5, 5.0 * (1.0 - math.exp(-(k * 0.5) / (r * c * 1e-6)))) for k in range(11)) + 'tau = %.2f s' % (r * c * 1e-6))(*map(float, i.split())),
 explain='Use an integer loop counter i and compute t = i * 0.5 inside the loop; this avoids the rounding drift you get from repeatedly adding 0.5 to a double. exp() comes from <math.h>.',
 steps=['tau = R * C * 1e-6', 'Print the header.', 'for i = 0..10: t = i * 0.5; vc = 5 * (1 - exp(-t / tau)); print', 'Print tau.'],
 concepts=['for loop with an int counter', 'exp() from math.h', 'field widths in printf'], mistakes=['Using a double as the loop counter with != comparison.', 'Forgetting the 1e-6 unit conversion.'])

add(id='L2-05', level=2, title='Minimum, maximum and mean of readings', topic='Arrays and loops', lec='Lecture 5', basis='Pattern of Lab 5 Task 1 (12 hourly temperatures: min, max, mean)',
 statement='Read n and then n readings (real numbers). Print the minimum with its index, the maximum with its index (the FIRST index if repeated) and the mean.',
 inp='n (1..50) followed by n real numbers.', out='min = <v> at index <i>\nmax = <v> at index <i>\nmean = <m>   (values %.2f, mean %.3f)',
 starter='#include <stdio.h>\n\n#define MAXN 50\n\nint main(void)\n{\n    double v[MAXN];\n    int n = 0;\n    scanf("%d", &n);\n    /* read n values, then find min, max, mean */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\n#define MAXN 50\n\nint main(void)\n{\n    double v[MAXN];\n    int n = 0;\n    scanf("%d", &n);\n    for (int i = 0; i < n; i++) {\n        scanf("%lf", &v[i]);\n    }\n    double sum = 0.0, min = v[0], max = v[0];\n    int imin = 0, imax = 0;\n    for (int i = 0; i < n; i++) {\n        sum += v[i];\n        if (v[i] < min) { min = v[i]; imin = i; }\n        if (v[i] > max) { max = v[i]; imax = i; }\n    }\n    printf("min = %.2f at index %d\\n", min, imin);\n    printf("max = %.2f at index %d\\n", max, imax);\n    printf("mean = %.3f\\n", sum / n);\n    return 0;\n}\n',
 tests=[T('5 21.5 19.0 25.25 19.0 23.0', 'min = 19.00 at index 1\nmax = 25.25 at index 2\nmean = 21.550'), T('1 7.5', 'min = 7.50 at index 0\nmax = 7.50 at index 0\nmean = 7.500'), T('4 -3 -8 -1 -8', None, True), T('6 3.28 3.31 3.30 3.12 3.29 3.35', None, True), T('3 100 100 100', None, True)],
 oracle=lambda i: (lambda t: (lambda n, v: 'min = %.2f at index %d\nmax = %.2f at index %d\nmean = %.3f' % (min(v), v.index(min(v)), max(v), v.index(max(v)), sum(v) / n))(int(t[0]), list(map(float, t[1:]))))(i.split()),
 explain='Start min and max at v[0] (not at 0) so negative data works. Use < and > (not <= / >=) so the FIRST index is kept for ties. Divide the sum by n as a double.',
 steps=['Read n and fill the array with a loop (i < n).', 'Initialise min = max = v[0].', 'One loop: add to sum and update min/max with their indices.', 'mean = sum / n.'],
 concepts=['array declaration', 'bounds i < n', 'running min/max/sum'], mistakes=['Starting min at 0 (wrong for positive data) or max at 0 (wrong for negative data).', 'Loop condition i <= n (out of bounds).', 'Declaring sum without initialising it.'])

add(id='L2-06', level=2, title='Over-current alarm search', topic='Arrays: search with break', lec='Lecture 5', basis='Pattern of the Lecture 5 "first over-current sample" example',
 statement='Read n, a trip level T and n current samples. Print how many samples are ABOVE T (strictly greater) and the index of the first such sample, or -1 if none.',
 inp='n (1..50), T, then n real numbers.', out='alarms = <count>\nfirst = <index or -1>',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    double i_load[50];\n    int n = 0;\n    double trip = 0.0;\n    scanf("%d %lf", &n, &trip);\n    /* read n samples, count the alarms, find the first */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    double i_load[50];\n    int n = 0;\n    double trip = 0.0;\n    scanf("%d %lf", &n, &trip);\n    int alarms = 0, first = -1;\n    for (int k = 0; k < n; k++) {\n        scanf("%lf", &i_load[k]);\n        if (i_load[k] > trip) {\n            alarms++;\n            if (first < 0) {\n                first = k;\n            }\n        }\n    }\n    printf("alarms = %d\\n", alarms);\n    printf("first = %d\\n", first);\n    return 0;\n}\n',
 tests=[T('10 1.5 0.82 0.85 0.91 1.10 1.32 1.58 1.61 1.44 1.20 0.95', 'alarms = 2\nfirst = 5'), T('3 2.0 0.5 0.6 0.7', 'alarms = 0\nfirst = -1'), T('4 1.0 1.0 1.0 1.0 1.0', None, True), T('1 0.5 0.9', None, True), T('5 0.0 0.1 0.2 0.3 0.4 0.5', None, True)],
 oracle=lambda i: (lambda t: (lambda n, T, v: 'alarms = %d\nfirst = %d' % (sum(x > T for x in v), next((k for k, x in enumerate(v) if x > T), -1)))(int(t[0]), float(t[1]), list(map(float, t[2:]))))(i.split()),
 explain='-1 is a good "not found" marker because it can never be a valid index. The first index is recorded only while first is still -1. Remember the comparison is strict (>).',
 steps=['first = -1, alarms = 0.', 'For each sample: if > trip, alarms++; if first is still -1 set first = k.', 'Print both.'],
 concepts=['sentinel value -1', 'counting', 'strict comparison'], mistakes=['Using >= instead of >.', 'Overwriting first every time (gives the LAST index).'])

add(id='L2-07', level=2, title='Resistor network functions', topic='Writing functions', lec='Lecture 6', basis='Pattern of Lab 6 Task 1 (series, parallel, divider)',
 statement='Write three functions: series(r1, r2) returns r1 + r2; parallel(r1, r2) returns r1 * r2 / (r1 + r2); divider(vin, r_top, r_bottom) returns vin * r_bottom / (r_top + r_bottom). Do NOT write main(): the platform supplies it. The sample main is shown below.',
 inp='No input (a hidden main() calls your functions).', out='With the sample main:\nseries      = 3200.0 ohm\nparallel    = 687.5 ohm\n(R1+R2)||R3 = 1903.8 ohm\ndivider     = 3.837 V',
 starter='#include <stdio.h>\n\ndouble series(double r1, double r2);\ndouble parallel(double r1, double r2);\ndouble divider(double vin, double r_top, double r_bottom);\n\n/* write the three functions below (no main) */\n',
 sample_main='int main(void)\n{\n    const double R1 = 1000.0, R2 = 2200.0, R3 = 4700.0;\n    printf("series      = %.1f ohm\\n", series(R1, R2));\n    printf("parallel    = %.1f ohm\\n", parallel(R1, R2));\n    printf("(R1+R2)||R3 = %.1f ohm\\n", parallel(series(R1, R2), R3));\n    printf("divider     = %.3f V\\n", divider(12.0, 10000.0, 4700.0));\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\ndouble series(double r1, double r2);\ndouble parallel(double r1, double r2);\ndouble divider(double vin, double r_top, double r_bottom);\n\ndouble series(double r1, double r2)\n{\n    return r1 + r2;\n}\n\ndouble parallel(double r1, double r2)\n{\n    return r1 * r2 / (r1 + r2);\n}\n\ndouble divider(double vin, double r_top, double r_bottom)\n{\n    return vin * r_bottom / (r_top + r_bottom);\n}\n',
 tests=[T('', 'series      = 3200.0 ohm\nparallel    = 687.5 ohm\n(R1+R2)||R3 = 1903.8 ohm\ndivider     = 3.837 V', harness='#include <stdio.h>\nint main(void)\n{\n    const double R1 = 1000.0, R2 = 2200.0, R3 = 4700.0;\n    printf("series      = %.1f ohm\\n", series(R1, R2));\n    printf("parallel    = %.1f ohm\\n", parallel(R1, R2));\n    printf("(R1+R2)||R3 = %.1f ohm\\n", parallel(series(R1, R2), R3));\n    printf("divider     = %.3f V\\n", divider(12.0, 10000.0, 4700.0));\n    return 0;\n}\n'),
        T('', 'series      = 200.0 ohm\nparallel    = 50.0 ohm\n(R1+R2)||R3 = 40.0 ohm\ndivider     = 2.500 V', True, harness='#include <stdio.h>\nint main(void)\n{\n    const double R1 = 100.0, R2 = 100.0, R3 = 50.0;\n    printf("series      = %.1f ohm\\n", series(R1, R2));\n    printf("parallel    = %.1f ohm\\n", parallel(R1, R2));\n    printf("(R1+R2)||R3 = %.1f ohm\\n", parallel(series(R1, R2), R3));\n    printf("divider     = %.3f V\\n", divider(5.0, 1000.0, 1000.0));\n    return 0;\n}\n'),
        T('', 'series      = 800.0 ohm\nparallel    = 193.9 ohm\n(R1+R2)||R3 = 444.4 ohm\ndivider     = 1.361 V', True, harness='#include <stdio.h>\nint main(void)\n{\n    const double R1 = 470.0, R2 = 330.0, R3 = 1000.0;\n    printf("series      = %.1f ohm\\n", series(R1, R2));\n    printf("parallel    = %.1f ohm\\n", parallel(R1, R2));\n    printf("(R1+R2)||R3 = %.1f ohm\\n", parallel(series(R1, R2), R3));\n    printf("divider     = %.3f V\\n", divider(3.3, 470.0, 330.0));\n    return 0;\n}\n')],
 explain='Each function takes its inputs by value and returns one double. A prototype above main lets main call the function before its definition appears. The divider formula is Vout = Vin * R_bottom / (R_top + R_bottom).',
 steps=['Keep the prototypes at the top.', 'Write each function with the exact parameter list of its prototype.', 'return the formula as a double expression.'],
 concepts=['function definition vs prototype', 'parameters and return', 'composition parallel(series(a,b),c)'], mistakes=['Writing your own main() (duplicate definition).', 'Using int return types (truncates).', 'Forgetting the parentheses around (r1 + r2).'])

add(id='L2-08', level=2, title='Fix three loop bugs', topic='for loops: off-by-one, missing 0, stray semicolon', lec='Lecture 4', basis='Reconstructed from your Lab 4 Task 2 solution (the buggy original was not available)',
 statement='Three loops each contain ONE bug (an off-by-one error, a missing 0, and a stray semicolon). Fix them so the program prints exactly the output below.',
 inp='No input.', out='0x01 0x02 0x04 0x08 0x10 0x20 0x40 0x80\n3 2 1 0 launch\ntotal = 500 ohm',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    /* the eight bit masks */\n    for (int n = 0; n <= 8; n++) {\n        printf("0x%02X ", 1u << n);\n    }\n    printf("\\n");\n\n    /* countdown */\n    for (int i = 3; i > 0; i--) {\n        printf("%d ", i);\n    }\n    printf("launch\\n");\n\n    /* five 100-ohm resistors in series */\n    int total = 0;\n    for (int n = 0; n < 5; n++);\n    {\n        total += 100;\n    }\n    printf("total = %d ohm\\n", total);\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    for (int n = 0; n < 8; n++) {\n        printf("0x%02X ", 1u << n);\n    }\n    printf("\\n");\n\n    for (int i = 3; i >= 0; i--) {\n        printf("%d ", i);\n    }\n    printf("launch\\n");\n\n    int total = 0;\n    for (int n = 0; n < 5; n++) {\n        total += 100;\n    }\n    printf("total = %d ohm\\n", total);\n    return 0;\n}\n',
 tests=[T('', '0x01 0x02 0x04 0x08 0x10 0x20 0x40 0x80\n3 2 1 0 launch\ntotal = 500 ohm')],
 explain='(1) n <= 8 runs 9 times and prints 0x100: use n < 8. (2) i > 0 stops before printing 0: use i >= 0. (3) The semicolon after the for header makes an empty loop; the braces then run once: remove the semicolon.',
 steps=['Loop 1: change <= 8 to < 8.', 'Loop 2: change > 0 to >= 0.', 'Loop 3: delete the ; after the for (...).'],
 concepts=['loop bounds', 'empty loop body', 'reading the expected output carefully'], mistakes=['Fixing symptoms with extra code instead of the loop condition.', 'Missing the stray semicolon because the indentation looks right.'])

add(id='L2-09', level=2, title='Functions that change the caller\'s variables', topic='Pointers as parameters', lec='Lecture 7', basis='Pattern of Lab 7 Task 2 (three functions, one bug each)',
 statement='Write three functions: c_to_f(c, f) stores c * 9.0 / 5.0 + 32 in *f; order(a, b) swaps *a and *b only if *a > *b (so the smaller ends up in *a); count_alarm(count) adds 1 to *count. Do NOT write main().',
 inp='No input (a hidden main() calls your functions).', out='With the sample main:\n100 C = 212.0 F\nin order: 1.5 4.0\nalarms = 2',
 starter='#include <stdio.h>\n\nvoid c_to_f(double c, double *f);\nvoid order(double *a, double *b);\nvoid count_alarm(int *count);\n\n/* write the three functions below (no main) */\n',
 sample_main='int main(void)\n{\n    double f;\n    c_to_f(100.0, &f);\n    printf("100 C = %.1f F\\n", f);\n    double lo = 4.0, hi = 1.5;\n    order(&lo, &hi);\n    printf("in order: %.1f %.1f\\n", lo, hi);\n    int alarms = 0;\n    double amps[4] = {0.4, 1.3, 0.9, 1.1};\n    for (int i = 0; i < 4; i++) {\n        if (amps[i] > 1.0) {\n            count_alarm(&alarms);\n        }\n    }\n    printf("alarms = %d\\n", alarms);\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nvoid c_to_f(double c, double *f);\nvoid order(double *a, double *b);\nvoid count_alarm(int *count);\n\nvoid c_to_f(double c, double *f)\n{\n    *f = c * 9.0 / 5.0 + 32.0;\n}\n\nvoid order(double *a, double *b)\n{\n    if (*a > *b) {\n        double t = *a;\n        *a = *b;\n        *b = t;\n    }\n}\n\nvoid count_alarm(int *count)\n{\n    (*count)++;\n}\n',
 tests=[T('', '100 C = 212.0 F\nin order: 1.5 4.0\nalarms = 2', harness='#include <stdio.h>\nint main(void)\n{\n    double f;\n    c_to_f(100.0, &f);\n    printf("100 C = %.1f F\\n", f);\n    double lo = 4.0, hi = 1.5;\n    order(&lo, &hi);\n    printf("in order: %.1f %.1f\\n", lo, hi);\n    int alarms = 0;\n    double amps[4] = {0.4, 1.3, 0.9, 1.1};\n    for (int i = 0; i < 4; i++) {\n        if (amps[i] > 1.0) {\n            count_alarm(&alarms);\n        }\n    }\n    printf("alarms = %d\\n", alarms);\n    return 0;\n}\n'),
        T('', '37 C = 98.6 F\nin order: 2.0 2.0\nalarms = 3', True, harness='#include <stdio.h>\nint main(void)\n{\n    double f = 0.0;\n    c_to_f(37.0, &f);\n    printf("37 C = %.1f F\\n", f);\n    double lo = 2.0, hi = 2.0;\n    order(&lo, &hi);\n    printf("in order: %.1f %.1f\\n", lo, hi);\n    int alarms = 0;\n    count_alarm(&alarms);\n    count_alarm(&alarms);\n    count_alarm(&alarms);\n    printf("alarms = %d\\n", alarms);\n    return 0;\n}\n'),
        T('', '-40 C = -40.0 F\nin order: -3.0 5.5\nalarms = 11', True, harness='#include <stdio.h>\nint main(void)\n{\n    double f = 0.0;\n    c_to_f(-40.0, &f);\n    printf("-40 C = %.1f F\\n", f);\n    double lo = 5.5, hi = -3.0;\n    order(&lo, &hi);\n    printf("in order: %.1f %.1f\\n", lo, hi);\n    int alarms = 10;\n    count_alarm(&alarms);\n    printf("alarms = %d\\n", alarms);\n    return 0;\n}\n')],
 explain='A function can only change the caller\'s variable if it receives its ADDRESS. Write through the pointer with *p. Note (*count)++ needs the parentheses: *count++ would move the pointer instead.',
 steps=['c_to_f: *f = c * 9.0 / 5.0 + 32.0;', 'order: compare *a and *b, swap through a temporary.', 'count_alarm: (*count)++;'],
 concepts=['pointer parameters', 'dereference *', 'call by value vs by address'], mistakes=['*count++ (increments the pointer).', 'Using 9 / 5 (integer division) in c_to_f.', 'Swapping the pointers instead of the values they point to.'])

add(id='L2-10', level=2, title='Number triangle', topic='Nested loops', lec='Lecture 4', basis='Pattern of nested-loop pattern exercises',
 statement='Read n and print a triangle: row i (1 to n) contains the numbers 1 to i separated by single spaces.',
 inp='One integer n (1..9).', out='n lines.', starter='#include <stdio.h>\n\nint main(void)\n{\n    int n = 0;\n    scanf("%d", &n);\n    /* nested loops */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    int n = 0;\n    scanf("%d", &n);\n    for (int i = 1; i <= n; i++) {\n        for (int j = 1; j <= i; j++) {\n            if (j > 1) {\n                printf(" ");\n            }\n            printf("%d", j);\n        }\n        printf("\\n");\n    }\n    return 0;\n}\n',
 tests=[T('4', '1\n1 2\n1 2 3\n1 2 3 4'), T('1', '1'), T('6', None, True), T('9', None, True), T('2', None, True)],
 oracle=lambda i: '\n'.join(' '.join(str(j) for j in range(1, r + 1)) for r in range(1, int(i) + 1)),
 explain='The outer loop counts rows, the inner loop counts columns up to the current row number. A space is printed BEFORE every number except the first, so there is no trailing space.',
 steps=['Outer: i = 1..n.', 'Inner: j = 1..i, print a space before j when j > 1.', 'Print newline after the inner loop.'],
 concepts=['nested loops', 'inner limit depends on outer variable'], mistakes=['Inner loop limit n instead of i.', 'Forgetting the newline after the inner loop.'])

add(id='L2-11', level=2, title='Exponential moving average filter', topic='Loops: digital filter', lec='Lecture 4', basis='Pattern of Lab 4 Task 3 (EMA filter with alpha)',
 statement='Read alpha and n, then n samples x. Start with y = 0. For each sample compute y = y + alpha * (x - y) and print the step number (from 0), the sample and the filtered value.',
 inp='alpha n x0 x1 ... x(n-1)', out='For each sample: "%2d  %5.2f  %5.3f" (index, x, y).', constraints='1 <= n <= 30',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    double alpha = 0.0, y = 0.0, x = 0.0;\n    int n = 0;\n    scanf("%lf %d", &alpha, &n);\n    /* loop over the samples */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    double alpha = 0.0, y = 0.0, x = 0.0;\n    int n = 0;\n    scanf("%lf %d", &alpha, &n);\n    for (int k = 0; k < n; k++) {\n        scanf("%lf", &x);\n        y = y + alpha * (x - y);\n        printf("%2d  %5.2f  %5.3f\\n", k, x, y);\n    }\n    return 0;\n}\n',
 tests=[T('0.25 4 1.2 0.8 1.2 0.8'), T('0.5 3 1 1 1'), T('0.1 5 2 2 2 2 2', None, True), T('1.0 3 0.3 0.6 0.9', None, True)],
 oracle=ema_oracle,
 explain='The filter pulls y a fraction alpha of the way towards each new sample. Update y first, then print it. A small alpha smooths more but reacts more slowly.',
 steps=['y starts at 0.0.', 'For each sample: read x, y = y + alpha * (x - y).', 'Print k, x and y with the given formats.'],
 concepts=['accumulating loop', 'state kept between iterations'], mistakes=['Printing before updating y.', 'Resetting y inside the loop.'])

# =============================== LEVEL 3: EXAMINATION CHALLENGE ===============================
add(id='L3-01', level=3, title='Timer PSC / ARR finder', topic='Loops with search and break', lec='Lecture 4', basis='Pattern of the Lab 4 challenge (timer settings for any frequency)',
 statement='A timer runs from a 16 000 000 Hz clock. To produce a target frequency f you need ticks = 16000000 / f (integer division) and ticks = (PSC + 1) * (ARR + 1). Read f. If f is 0 or above 16 000 000 print "frequency out of range". Otherwise search PSC from 0 to 65535 for the SMALLEST PSC such that ticks is exactly divisible by (PSC + 1) and ARR = ticks / (PSC + 1) - 1 is at most 65535. Print the pair and the frequency really achieved, or "no exact PSC/ARR pair found".',
 inp='One unsigned integer f.', out='PSC = <psc>, ARR = <arr>, frequency = <hz> Hz   (hz printed with %.2f)',
 constraints='achieved = 16000000 / ((PSC + 1) * (ARR + 1)) as a double.',
 starter='#include <stdio.h>\n\n#define CLOCK_HZ 16000000u\n\nint main(void)\n{\n    unsigned f = 0;\n    scanf("%u", &f);\n    /* your code */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\n#define CLOCK_HZ 16000000u\n\nint main(void)\n{\n    unsigned f = 0;\n    scanf("%u", &f);\n    if (f == 0 || f > CLOCK_HZ) {\n        printf("frequency out of range\\n");\n        return 0;\n    }\n    unsigned ticks = CLOCK_HZ / f;\n    int found = 0;\n    for (unsigned psc = 0; psc <= 65535u; psc++) {\n        if (ticks % (psc + 1) == 0) {\n            unsigned arr = ticks / (psc + 1) - 1;\n            if (arr <= 65535u) {\n                double achieved = (double)CLOCK_HZ / ((psc + 1.0) * (arr + 1.0));\n                printf("PSC = %u, ARR = %u, frequency = %.2f Hz\\n", psc, arr, achieved);\n                found = 1;\n                break;\n            }\n        }\n    }\n    if (!found) {\n        printf("no exact PSC/ARR pair found\\n");\n    }\n    return 0;\n}\n',
 tests=[T('1000', 'PSC = 0, ARR = 15999, frequency = 1000.00 Hz'), T('0', 'frequency out of range'), T('16000000', None, True), T('1', None, True), T('16000001', 'frequency out of range', True), T('7', None, True), T('50', None, True)],
 oracle=lambda i: (lambda f: 'frequency out of range' if f == 0 or f > 16000000 else (lambda ticks: next(('PSC = %d, ARR = %d, frequency = %.2f Hz' % (p, ticks // (p + 1) - 1, 16000000 / ((p + 1) * (ticks // (p + 1)))) for p in range(65536) if ticks % (p + 1) == 0 and ticks // (p + 1) - 1 <= 65535), 'no exact PSC/ARR pair found'))(16000000 // f))(int(i)),
 explain='This is a search: loop over the candidates in increasing order, test the conditions, and break at the first success. A found flag tells you afterwards whether the loop succeeded. Use unsigned for the counters so 65535 + 1 does not overflow a 16-bit int.',
 steps=['Reject f == 0 or f > clock.', 'ticks = CLOCK_HZ / f.', 'for psc = 0..65535: if ticks % (psc+1) == 0 and arr fits in 16 bits -> print and break.', 'If nothing was found, print the failure message.'],
 concepts=['search loop with break', 'found flag', 'unsigned arithmetic', 'modulo for divisibility'], mistakes=['Not breaking, so many lines are printed.', 'Using int and overflowing near 65535.', 'Forgetting the range check (division by zero when f = 0).'])

add(id='L3-02', level=3, title='GPIO driver using a pointer to the port', topic='Pointers + bitwise operators', lec='Lecture 7', basis='Pattern of Lab 7 Task 3 (port driver taking a pointer)',
 statement='Write four functions that work on any 8-bit port passed by address: gpio_set(port, pin), gpio_clear(port, pin), gpio_toggle(port, pin), and gpio_read(port, pin) which returns 0 or 1. Each function must change or read ONLY the one bit. Do NOT write main().',
 inp='No input (a hidden main() calls your functions).', out='With the sample main:\nporta = 0x09\nportb = 0x71\nporta = 0x08\nrelay = 1, fan = 0',
 starter='#include <stdio.h>\n#include <stdint.h>\n\nvoid gpio_set(uint8_t *port, int pin);\nvoid gpio_clear(uint8_t *port, int pin);\nvoid gpio_toggle(uint8_t *port, int pin);\nint  gpio_read(uint8_t *port, int pin);\n\n/* write the four functions below (no main) */\n',
 sample_main='int main(void)\n{\n    uint8_t porta = 0x00;\n    uint8_t portb = 0xF0;\n    gpio_set(&porta, 0);\n    gpio_set(&porta, 3);\n    printf("porta = 0x%02X\\n", (unsigned)porta);\n    gpio_clear(&portb, 7);\n    gpio_toggle(&portb, 0);\n    printf("portb = 0x%02X\\n", (unsigned)portb);\n    gpio_toggle(&porta, 0);\n    printf("porta = 0x%02X\\n", (unsigned)porta);\n    printf("relay = %d, fan = %d\\n", gpio_read(&porta, 3), gpio_read(&portb, 7));\n    return 0;\n}\n',
 solution='#include <stdio.h>\n#include <stdint.h>\n\nvoid gpio_set(uint8_t *port, int pin);\nvoid gpio_clear(uint8_t *port, int pin);\nvoid gpio_toggle(uint8_t *port, int pin);\nint  gpio_read(uint8_t *port, int pin);\n\nvoid gpio_set(uint8_t *port, int pin)\n{\n    *port |= (uint8_t)(1u << pin);\n}\n\nvoid gpio_clear(uint8_t *port, int pin)\n{\n    *port &= (uint8_t)~(1u << pin);\n}\n\nvoid gpio_toggle(uint8_t *port, int pin)\n{\n    *port ^= (uint8_t)(1u << pin);\n}\n\nint gpio_read(uint8_t *port, int pin)\n{\n    return (*port >> pin) & 1u;\n}\n',
 tests=[T('', 'porta = 0x09\nportb = 0x71\nporta = 0x08\nrelay = 1, fan = 0', harness='#include <stdio.h>\nint main(void)\n{\n    uint8_t porta = 0x00;\n    uint8_t portb = 0xF0;\n    gpio_set(&porta, 0);\n    gpio_set(&porta, 3);\n    printf("porta = 0x%02X\\n", (unsigned)porta);\n    gpio_clear(&portb, 7);\n    gpio_toggle(&portb, 0);\n    printf("portb = 0x%02X\\n", (unsigned)portb);\n    gpio_toggle(&porta, 0);\n    printf("porta = 0x%02X\\n", (unsigned)porta);\n    printf("relay = %d, fan = %d\\n", gpio_read(&porta, 3), gpio_read(&portb, 7));\n    return 0;\n}\n'),
        T('', '0x7E\n0x7F\n0 1\n0x10', True, harness='#include <stdio.h>\nint main(void)\n{\n    uint8_t p = 0xFF;\n    gpio_clear(&p, 0);\n    gpio_clear(&p, 7);\n    printf("0x%02X\\n", (unsigned)p);\n    gpio_toggle(&p, 0);\n    printf("0x%02X\\n", (unsigned)p);\n    printf("%d %d\\n", gpio_read(&p, 7), gpio_read(&p, 6));\n    uint8_t q = 0;\n    gpio_set(&q, 4);\n    gpio_toggle(&q, 4);\n    gpio_toggle(&q, 4);\n    printf("0x%02X\\n", (unsigned)q);\n    return 0;\n}\n'),
        T('', '0x80\n0x00\n1\n0xFF', True, harness='#include <stdio.h>\nint main(void)\n{\n    uint8_t a = 0, b = 0xFF;\n    gpio_set(&a, 7);\n    printf("0x%02X\\n", (unsigned)a);\n    gpio_clear(&a, 7);\n    printf("0x%02X\\n", (unsigned)a);\n    printf("%d\\n", gpio_read(&b, 5));\n    gpio_set(&b, 2);\n    printf("0x%02X\\n", (unsigned)b);\n    return 0;\n}\n')],
 explain='The functions receive the address of the port, so *port is the real register. Build the mask with 1u << pin and use |= to set, &= ~mask to clear, ^= to toggle. gpio_read shifts the bit down and masks it with 1.',
 steps=['set: *port |= mask', 'clear: *port &= ~mask', 'toggle: *port ^= mask', 'read: (*port >> pin) & 1'],
 concepts=['uint8_t *', 'read-modify-write on *port', 'one-bit masks'], mistakes=['port |= mask on the pointer itself (changes the pointer).', 'Writing *port = mask (destroys the other bits).', 'Clearing with *port &= mask.'])

add(id='L3-03', level=3, title='Sensor node battery life', topic='Floating-point calculation', lec='Lecture 2', basis='Pattern of the Lab 2 challenge (15 mA for 50 ms each second, 2000 mAh battery)',
 statement='A sensor node draws active_mA for active_ms every period_ms and sleep_uA microamps for the rest of each period. Read active_mA, active_ms, sleep_uA, period_ms and the battery capacity in mAh. Print the duty cycle in percent, the average current in mA and the battery life in hours and days.',
 inp='Five real numbers: active_mA active_ms sleep_uA period_ms capacity_mAh.', out='Duty cycle      : %.2f %%\nAverage current : %.4f mA\nBattery life    : %.1f hours (%.1f days)', constraints='duty = active_ms / period_ms; avg = active_mA * duty + (sleep_uA / 1000) * (1 - duty); hours = capacity / avg. Watch for integer division.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    double act_ma, act_ms, sleep_ua, period_ms, cap_mah;\n    scanf("%lf %lf %lf %lf %lf", &act_ma, &act_ms, &sleep_ua, &period_ms, &cap_mah);\n    /* your code */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    double act_ma, act_ms, sleep_ua, period_ms, cap_mah;\n    scanf("%lf %lf %lf %lf %lf", &act_ma, &act_ms, &sleep_ua, &period_ms, &cap_mah);\n    double duty = act_ms / period_ms;\n    double avg_ma = act_ma * duty + (sleep_ua / 1000.0) * (1.0 - duty);\n    double hours = cap_mah / avg_ma;\n    printf("Duty cycle      : %.2f %%\\n", duty * 100.0);\n    printf("Average current : %.4f mA\\n", avg_ma);\n    printf("Battery life    : %.1f hours (%.1f days)\\n", hours, hours / 24.0);\n    return 0;\n}\n',
 tests=[T('15 50 10 1000 2000', 'Duty cycle      : 5.00 %\nAverage current : 0.7595 mA\nBattery life    : 2633.3 hours (109.7 days)'), T('20 100 5 1000 1000', None, True), T('10 10 1 500 220', None, True), T('50 200 20 2000 3000', None, True)],
 oracle=lambda i: (lambda a, ams, s, p, c: (lambda d: (lambda avg: 'Duty cycle      : %.2f %%\nAverage current : %.4f mA\nBattery life    : %.1f hours (%.1f days)' % (d * 100, avg, c / avg, c / avg / 24))(a * d + s / 1000 * (1 - d)))(ams / p))(*map(float, i.split())),
 explain='All quantities are doubles. Convert microamps to milliamps (divide by 1000) before mixing. The average current is a weighted mean of the active and sleep currents. Reading the values as doubles also avoids the integer-division trap.',
 steps=['duty = active_ms / period_ms (as doubles).', 'avg = act * duty + sleep(mA) * (1 - duty).', 'hours = capacity / avg; days = hours / 24.'],
 concepts=['unit conversion', 'weighted average', 'avoiding integer division'], mistakes=['Forgetting to convert uA to mA.', 'Using %d with doubles.', 'Printing % without %% in the format.'])

add(id='L3-04', level=3, title='Battery charger state machine', topic='Loops + enum state machine', lec='Lectures 3-4', basis='Pattern of the Lab 4 challenge (charger state machine in a loop, whole millivolts)',
 statement='A charger has states IDLE, CHARGING and FULL. It starts in IDLE with a battery voltage read in mV. Each STEP: in IDLE, go to CHARGING if v < 4200, else to FULL; in CHARGING, add 50 mV and go to FULL if v >= 4200. Print one line after every step until the state is FULL (include the step that reaches FULL).',
 inp='One integer: starting voltage in mV.', out='step %2d  v = %d mV  <STATE>   (STATE is IDLE, CHARGING or FULL)',
 starter='#include <stdio.h>\n\nenum state { IDLE, CHARGING, FULL };\n\nint main(void)\n{\n    int v = 0;\n    scanf("%d", &v);\n    const char *names[] = { "IDLE", "CHARGING", "FULL" };\n    enum state s = IDLE;\n    int step = 0;\n    /* run the machine */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nenum state { IDLE, CHARGING, FULL };\n\nint main(void)\n{\n    int v = 0;\n    scanf("%d", &v);\n    const char *names[] = { "IDLE", "CHARGING", "FULL" };\n    enum state s = IDLE;\n    int step = 0;\n    while (s != FULL) {\n        step++;\n        if (s == IDLE) {\n            s = (v < 4200) ? CHARGING : FULL;\n        } else if (s == CHARGING) {\n            v += 50;\n            if (v >= 4200) {\n                s = FULL;\n            }\n        }\n        printf("step %2d  v = %d mV  %s\\n", step, v, names[s]);\n    }\n    return 0;\n}\n',
 tests=[T('4100', 'step  1  v = 4100 mV  CHARGING\nstep  2  v = 4150 mV  CHARGING\nstep  3  v = 4200 mV  FULL'), T('4300', 'step  1  v = 4300 mV  FULL'), T('3600', None, True), T('4199', None, True), T('4200', None, True), T('3000', None, True)],
 oracle=charger_oracle,
 explain='A state machine keeps the current state in a variable and uses a loop with if / else-if on that state. Updating the state and the data, then printing, produces one line per step. The loop ends when the state becomes FULL.',
 steps=['s = IDLE, step = 0.', 'while (s != FULL): step++, act according to s.', 'Print after each step using names[s].'],
 concepts=['enum', 'state machine in a while loop', 'array of names indexed by enum'], mistakes=['Printing before the state change.', 'Forgetting the case v >= 4200 at the start (infinite loop).'])

add(id='L3-05', level=3, title='Thermistor lookup with interpolation', topic='Arrays: lookup table', lec='Lecture 5', basis='Pattern of the Lab 5 challenge (thermistor table + linear interpolation)',
 statement='Use this calibration table (ADC count -> temperature in degrees C): 500->85.0, 1000->60.0, 1500->45.0, 2000->35.0, 2500->25.0, 3000->15.0, 3500->0.0. Read an ADC count. If it is outside 500..3500 print "out of range". Otherwise find the two table entries that surround it and linearly interpolate: t = t0 + (t1 - t0) * (c - c0) / (c1 - c0). Print the temperature with 1 decimal and the text " C".',
 inp='One integer count.', out='<temperature> C   or   out of range',
 starter='#include <stdio.h>\n\n#define N 7\n\nint main(void)\n{\n    const int    counts[N] = { 500, 1000, 1500, 2000, 2500, 3000, 3500 };\n    const double temps[N]  = { 85.0, 60.0, 45.0, 35.0, 25.0, 15.0, 0.0 };\n    int c = 0;\n    scanf("%d", &c);\n    /* your code */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\n#define N 7\n\nint main(void)\n{\n    const int    counts[N] = { 500, 1000, 1500, 2000, 2500, 3000, 3500 };\n    const double temps[N]  = { 85.0, 60.0, 45.0, 35.0, 25.0, 15.0, 0.0 };\n    int c = 0;\n    scanf("%d", &c);\n    if (c < counts[0] || c > counts[N - 1]) {\n        printf("out of range\\n");\n        return 0;\n    }\n    for (int i = 0; i < N - 1; i++) {\n        if (c >= counts[i] && c <= counts[i + 1]) {\n            double t = temps[i] + (temps[i + 1] - temps[i]) * (double)(c - counts[i]) / (counts[i + 1] - counts[i]);\n            printf("%.1f C\\n", t);\n            break;\n        }\n    }\n    return 0;\n}\n',
 tests=[T('1250', '52.5 C'), T('400', 'out of range'), T('500', '85.0 C', True), T('3500', '0.0 C', True), T('3250', '7.5 C', True), T('2000', '35.0 C', True), T('1800', None, True), T('3501', 'out of range', True)],
 oracle=lambda i: (lambda c: 'out of range' if c < 500 or c > 3500 else next('%.1f C' % (t0 + (t1 - t0) * (c - c0) / (c1 - c0)) for (c0, t0), (c1, t1) in zip(list(zip([500, 1000, 1500, 2000, 2500, 3000, 3500], [85.0, 60.0, 45.0, 35.0, 25.0, 15.0, 0.0])), list(zip([500, 1000, 1500, 2000, 2500, 3000, 3500], [85.0, 60.0, 45.0, 35.0, 25.0, 15.0, 0.0]))[1:]) if c0 <= c <= c1))(int(i)),
 explain='Scan the table for the segment [counts[i], counts[i+1]] containing c. Within the segment the temperature changes linearly. Cast the numerator to double so (c - c0) / (c1 - c0) does not become integer division.',
 steps=['Range-check against the first and last count.', 'Loop i = 0 .. N-2 to find the segment (use N-1 so i+1 stays in bounds).', 'Interpolate with doubles, print, break.'],
 concepts=['lookup table', 'bounds i < N-1', 'linear interpolation', 'integer division trap'], mistakes=['Loop to i < N and reading counts[N] (out of bounds).', 'Integer division in (c - c0) / (c1 - c0).'])

add(id='L3-06', level=3, title='Moving average with a ring buffer', topic='Arrays: ring buffer', lec='Lecture 5', basis='Pattern of the Lab 5 challenge (moving average of the last N samples with a ring buffer)',
 statement='Read n then n samples. After each new sample print the average of the last 4 samples (or of all samples so far if fewer than 4 have arrived). Use a 4-element array as a ring buffer: the newest sample overwrites the oldest.',
 inp='n (1..30) then n real numbers.', out='One line per sample: "avg = %.2f"', constraints='head = (head + 1) % 4 wraps the index.',
 starter='#include <stdio.h>\n\n#define W 4\n\nint main(void)\n{\n    double buf[W] = {0};\n    int n = 0, count = 0, head = 0;\n    scanf("%d", &n);\n    /* your code */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\n#define W 4\n\nint main(void)\n{\n    double buf[W] = {0};\n    int n = 0, count = 0, head = 0;\n    scanf("%d", &n);\n    for (int k = 0; k < n; k++) {\n        double x;\n        scanf("%lf", &x);\n        buf[head] = x;\n        head = (head + 1) % W;\n        if (count < W) {\n            count++;\n        }\n        double sum = 0.0;\n        for (int i = 0; i < count; i++) {\n            sum += buf[i];\n        }\n        printf("avg = %.2f\\n", sum / count);\n    }\n    return 0;\n}\n',
 tests=[T('6 1 2 3 4 5 6', 'avg = 1.00\navg = 1.50\navg = 2.00\navg = 2.50\navg = 3.50\navg = 4.50'), T('2 10 20', 'avg = 10.00\navg = 15.00'), T('7 5 5 5 5 9 9 9', None, True), T('1 3.3', None, True), T('5 -1 1 -1 1 -1', None, True)],
 oracle=lambda i: (lambda t: (lambda n, xs: '\n'.join('avg = %.2f' % (sum(xs[max(0, k - 3):k + 1]) / len(xs[max(0, k - 3):k + 1])) for k in range(n)))(int(t[0]), list(map(float, t[1:]))))(i.split()),
 explain='The buffer always holds the last W samples, in rotating order. Because only the SUM matters, the order inside the buffer is irrelevant. count tracks how many slots are filled so early averages divide by the right number.',
 steps=['Write the sample at buf[head], then head = (head + 1) % W.', 'count grows to at most W.', 'Sum the first count slots and divide by count.'],
 concepts=['ring buffer index with %', 'partial window at the start', 'nested loop'], mistakes=['Dividing by W before the buffer is full.', 'Forgetting to wrap the index (out-of-bounds write).'])

add(id='L3-07', level=3, title='TS-100 sensor driver', topic='Pointers: output parameter and error codes', lec='Lecture 7', basis='Pattern of the Lab 7 challenge (ts100_read returns 0 or -1 and gives the temperature through a pointer)',
 statement='Write int ts100_read(double *temp). It calls the provided sensor_raw() once. The raw value is the temperature in tenths of a degree. If the raw value is outside -400..1250 (inclusive range is valid) return -1 and leave *temp UNCHANGED. Otherwise store raw / 10.0 in *temp and return 0. Do NOT write main() or sensor_raw().',
 inp='No input (a hidden main() calls your function).', out='With the sample main:\nrc=0 t=25.3\nrc=0 t=-40.0\nrc=0 t=125.0\nrc=-1 t=-999.0\nrc=-1 t=-999.0',
 starter='#include <stdio.h>\n\nint sensor_raw(void);          /* provided: returns the next raw reading */\nint ts100_read(double *temp);\n\n/* write ts100_read below (no main) */\n',
 sample_main='static const int seq[] = {253, -400, 1250, 1251, -32768};\nstatic int idx = 0;\nint sensor_raw(void) { return seq[idx++]; }\nint main(void)\n{\n    for (int i = 0; i < 5; i++) {\n        double t = -999.0;\n        int rc = ts100_read(&t);\n        printf("rc=%d t=%.1f\\n", rc, t);\n    }\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint sensor_raw(void);\nint ts100_read(double *temp);\n\nint ts100_read(double *temp)\n{\n    int raw = sensor_raw();\n    if (raw < -400 || raw > 1250) {\n        return -1;\n    }\n    *temp = raw / 10.0;\n    return 0;\n}\n',
 tests=[T('', 'rc=0 t=25.3\nrc=0 t=-40.0\nrc=0 t=125.0\nrc=-1 t=-999.0\nrc=-1 t=-999.0', harness='#include <stdio.h>\nstatic const int seq[] = {253, -400, 1250, 1251, -32768};\nstatic int idx = 0;\nint sensor_raw(void) { return seq[idx++]; }\nint main(void)\n{\n    for (int i = 0; i < 5; i++) {\n        double t = -999.0;\n        int rc = ts100_read(&t);\n        printf("rc=%d t=%.1f\\n", rc, t);\n    }\n    return 0;\n}\n'),
        T('', 'rc=0 t=0.0\nrc=0 t=0.1\nrc=0 t=-0.1\nrc=-1 t=-999.0\nrc=0 t=100.0', True, harness='#include <stdio.h>\nstatic const int seq[] = {0, 1, -1, 1251, 1000};\nstatic int idx = 0;\nint sensor_raw(void) { return seq[idx++]; }\nint main(void)\n{\n    for (int i = 0; i < 5; i++) {\n        double t = -999.0;\n        int rc = ts100_read(&t);\n        printf("rc=%d t=%.1f\\n", rc, t);\n    }\n    return 0;\n}\n'),
        T('', 'rc=-1 t=7.0\nrc=0 t=-0.1', True, harness='#include <stdio.h>\nstatic const int seq[] = {-401, -1};\nstatic int idx = 0;\nint sensor_raw(void) { return seq[idx++]; }\nint main(void)\n{\n    double t = 7.0;\n    printf("rc=%d t=%.1f\\n", ts100_read(&t), t);\n    printf("rc=%d t=%.1f\\n", ts100_read(&t), t);\n    return 0;\n}\n')],
 explain='The return value reports success or failure; the measured value travels back through the pointer. Call sensor_raw() exactly once per ts100_read. On error do not touch *temp, so the caller keeps its old value.',
 steps=['raw = sensor_raw();', 'if raw is out of range: return -1;', '*temp = raw / 10.0; return 0;'],
 concepts=['output parameter', 'return codes', 'raw / 10.0 real division'], mistakes=['raw / 10 (integer division).', 'Writing to *temp before checking the range.', 'Calling sensor_raw twice (skips readings).'])

add(id='L3-08', level=3, title='Replace recursion with loops', topic='Functions and loops', lec='Lecture 6', basis='Pattern of the Lab 6 challenge (rewrite the recursive ladder with a loop)',
 statement='Write three functions WITHOUT recursion: unsigned long factorial(unsigned n) (0! = 1), int sum_to(int n) returning 1 + 2 + ... + n (0 for n <= 0) and int count_bits(unsigned char v) returning the number of 1 bits in v. Do NOT write main().',
 inp='No input (a hidden main() calls your functions).', out='With the sample main:\n120 1\n10 0\n6',
 starter='#include <stdio.h>\n\nunsigned long factorial(unsigned n);\nint sum_to(int n);\nint count_bits(unsigned char v);\n\n/* write the three functions below (no main) */\n',
 sample_main='int main(void)\n{\n    printf("%lu %lu\\n", factorial(5), factorial(0));\n    printf("%d %d\\n", sum_to(4), sum_to(0));\n    printf("%d\\n", count_bits(0xB7));\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nunsigned long factorial(unsigned n);\nint sum_to(int n);\nint count_bits(unsigned char v);\n\nunsigned long factorial(unsigned n)\n{\n    unsigned long r = 1;\n    for (unsigned i = 2; i <= n; i++) {\n        r *= i;\n    }\n    return r;\n}\n\nint sum_to(int n)\n{\n    int s = 0;\n    for (int i = 1; i <= n; i++) {\n        s += i;\n    }\n    return s;\n}\n\nint count_bits(unsigned char v)\n{\n    int c = 0;\n    for (int i = 0; i < 8; i++) {\n        c += (v >> i) & 1;\n    }\n    return c;\n}\n',
 tests=[T('', '120 1\n10 0\n6', harness='#include <stdio.h>\nint main(void)\n{\n    printf("%lu %lu\\n", factorial(5), factorial(0));\n    printf("%d %d\\n", sum_to(4), sum_to(0));\n    printf("%d\\n", count_bits(0xB7));\n    return 0;\n}\n'),
        T('', '3628800 1\n5050 0\n8 0 1', True, harness='#include <stdio.h>\nint main(void)\n{\n    printf("%lu %lu\\n", factorial(10), factorial(1));\n    printf("%d %d\\n", sum_to(100), sum_to(-5));\n    printf("%d %d %d\\n", count_bits(255), count_bits(0), count_bits(0x80));\n    return 0;\n}\n'),
        T('', '24 2\n55 1\n4', True, harness='#include <stdio.h>\nint main(void)\n{\n    printf("%lu %lu\\n", factorial(4), factorial(2));\n    printf("%d %d\\n", sum_to(10), sum_to(1));\n    printf("%d\\n", count_bits(0x55));\n    return 0;\n}\n')],
 explain='Each recursive definition becomes an accumulator and a loop. Start the accumulator with the identity value (1 for products, 0 for sums). For counting bits, test each of the 8 positions with (v >> i) & 1.',
 steps=['factorial: r = 1; multiply by 2..n.', 'sum_to: s = 0; add 1..n (no iterations if n <= 0).', 'count_bits: loop over 8 bit positions and add (v >> i) & 1.'],
 concepts=['accumulator pattern', 'loop bounds for n = 0', 'bit counting'], mistakes=['Starting the product at 0.', 'Looping i < n and missing the last term.'])

add(id='L3-09', level=3, title='Sort and find the median', topic='Arrays: sorting', lec='Lecture 5', basis='Generated examination-style task (arrays + nested loops)',
 statement='Read n integers. Sort them in ascending order (write your own sort, for example bubble sort), print the sorted list on one line separated by spaces, then print the median. For an even n the median is the mean of the two middle values.',
 inp='n (1..20) followed by n integers.', out='<sorted values separated by spaces>\nmedian = <value with 1 decimal>', constraints='The median is always printed with %.1f.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    int a[20];\n    int n = 0;\n    scanf("%d", &n);\n    for (int i = 0; i < n; i++) {\n        scanf("%d", &a[i]);\n    }\n    /* sort, then print */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    int a[20];\n    int n = 0;\n    scanf("%d", &n);\n    for (int i = 0; i < n; i++) {\n        scanf("%d", &a[i]);\n    }\n    for (int pass = 0; pass < n - 1; pass++) {\n        for (int i = 0; i < n - 1 - pass; i++) {\n            if (a[i] > a[i + 1]) {\n                int t = a[i];\n                a[i] = a[i + 1];\n                a[i + 1] = t;\n            }\n        }\n    }\n    for (int i = 0; i < n; i++) {\n        if (i > 0) {\n            printf(" ");\n        }\n        printf("%d", a[i]);\n    }\n    printf("\\n");\n    double median = (n % 2 == 1) ? a[n / 2] : (a[n / 2 - 1] + a[n / 2]) / 2.0;\n    printf("median = %.1f\\n", median);\n    return 0;\n}\n',
 tests=[T('5 9 2 7 4 1', '1 2 4 7 9\nmedian = 4.0'), T('4 10 -2 8 0', '-2 0 8 10\nmedian = 4.0'), T('1 42', '42\nmedian = 42.0', True), T('6 5 5 5 1 1 1', None, True), T('2 3 4', None, True), T('7 -5 -4 -3 -2 -1 0 1', None, True)],
 oracle=lambda i: (lambda t: (lambda n, xs: ' '.join(map(str, sorted(xs))) + '\nmedian = %.1f' % ((lambda s: s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2)(sorted(xs))))(int(t[0]), list(map(int, t[1:]))))(i.split()),
 explain='Bubble sort repeatedly swaps neighbours that are in the wrong order; after pass k the k largest values are in place, so the inner loop can stop earlier. For the median use index n/2 when n is odd, otherwise average a[n/2 - 1] and a[n/2], dividing by 2.0 to keep the .5.',
 steps=['Read the array.', 'Nested loops compare a[i] and a[i+1]; swap through a temporary.', 'Print with a space BEFORE every value except the first.', 'Median by parity of n.'],
 concepts=['nested loops', 'swap with temporary', 'integer vs real division for the median'], mistakes=['Inner loop to n instead of n-1-pass (reads a[n]).', 'Dividing the two middle values by 2 (integer division).', 'Trailing space at the end of the list.'])

add(id='L3-10', level=3, title='Digit tools and primality', topic='Loops with / and %', lec='Lecture 4', basis='Generated examination-style task (digit manipulation + prime test)',
 statement='Read a positive integer n. Print the sum of its digits, the number with its digits reversed (leading zeros disappear, e.g. 1200 reversed is 21) and whether n is prime.',
 inp='One integer n (1..1000000).', out='digit sum = <s>\nreversed = <r>\n<prime | not prime>', constraints='1 is not prime.',
 starter='#include <stdio.h>\n\nint main(void)\n{\n    int n = 0;\n    scanf("%d", &n);\n    /* your code */\n    return 0;\n}\n',
 solution='#include <stdio.h>\n\nint main(void)\n{\n    int n = 0;\n    scanf("%d", &n);\n    int sum = 0, rev = 0;\n    for (int m = n; m > 0; m /= 10) {\n        sum += m % 10;\n        rev = rev * 10 + m % 10;\n    }\n    printf("digit sum = %d\\n", sum);\n    printf("reversed = %d\\n", rev);\n    int prime = (n >= 2);\n    for (int d = 2; (long)d * d <= n && prime; d++) {\n        if (n % d == 0) {\n            prime = 0;\n        }\n    }\n    printf("%s\\n", prime ? "prime" : "not prime");\n    return 0;\n}\n',
 tests=[T('1234', 'digit sum = 10\nreversed = 4321\nnot prime'), T('97', 'digit sum = 16\nreversed = 79\nprime'), T('1', 'digit sum = 1\nreversed = 1\nnot prime', True), T('1200', 'digit sum = 3\nreversed = 21\nnot prime', True), T('2', None, True), T('999983', None, True), T('1000000', None, True)],
 oracle=lambda i: (lambda n: 'digit sum = %d\nreversed = %d\n%s' % (sum(map(int, str(n))), int(str(n)[::-1]), 'prime' if n >= 2 and all(n % d for d in range(2, int(n ** 0.5) + 1)) else 'not prime'))(int(i)),
 explain='n % 10 is the last digit and n / 10 removes it, so one loop gives both the digit sum and the reversed number (rev = rev * 10 + digit). A number is prime if no d from 2 up to sqrt(n) divides it, so the test loop only needs d * d <= n.',
 steps=['Loop while m > 0: take m % 10, then m /= 10.', 'Accumulate sum and rev.', 'Test divisors d = 2.. while d*d <= n.', 'Handle n = 1 as not prime.'],
 concepts=['digit extraction with % and /', 'prime test up to sqrt(n)', 'flag variable'], mistakes=['Treating 1 as prime.', 'Testing all divisors to n (too slow, but correct) or only to n/2 incorrectly.', 'Using d * d with int and overflowing for big n.'])
