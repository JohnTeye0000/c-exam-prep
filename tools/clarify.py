"""Make the coding questions explicit: exact input/output formats, step-by-step 'what to do', and a worked example.
Idempotent: applies overrides by question id to data/coding_full.json (fields: inp, out, todo, walk)."""
import json
import os

path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'coding_full.json')

C = {}


def q(i, inp=None, out=None, todo=None, walk=None):
    C[i] = {k: v for k, v in dict(inp=inp, out=out, todo=todo, walk=walk).items() if v is not None}


q('L1-01', out='Exactly these four lines (a TAB character separates the columns; every line ends with a newline):\nPart<TAB>Value<TAB>Use\nResistor<TAB>220 ohm<TAB>LED limit\nLED<TAB>Red<TAB>Indicator\nSaved at: C:\\labs\\parts.txt',
  todo=['Use four printf calls, one per line, each ending with \\n.',
        'Write \\t inside the string wherever the output has a tab. Do not type spaces instead: the checker compares characters.',
        'A backslash is the escape character in C. To PRINT one backslash you must WRITE two: "C:\\\\labs\\\\parts.txt".'],
  walk='printf("Saved at: C:\\\\labs\\\\parts.txt\\n");  prints  Saved at: C:\\labs\\parts.txt\nprintf("Part\\tValue\\tUse\\n");  prints  Part, a tab, Value, a tab, Use.')
q('L1-02', inp='Two real numbers on one line: V (volts) then R (ohms), R > 0. Read them with scanf("%lf %lf", &v, &r).',
  out='Two lines:\nI = %.2f mA\nP = %.2f mW\n(the current, then the power, each with 2 decimal places)',
  todo=['Read V and R as double.', 'Current in mA: I = V / R * 1000.', 'Power in mW: P = V * V / R * 1000.', 'Print both with printf and %.2f.'],
  walk='Input 5 220:  V = 5, R = 220.\nI = 5 / 220 * 1000 = 22.727... -> printed 22.73\nP = 5 * 5 / 220 * 1000 = 113.636... -> printed 113.64\nOutput:\nI = 22.73 mA\nP = 113.64 mW')
q('L1-03', out='Exactly these three lines:\nSupply voltage : 3.3 V\nLED current    : 20 mA\nPower (V x I)  : 0.066 W',
  todo=['Compile and read the two warnings. Each says a printf format does not match the argument it is given.',
        'Match the specifier to the TYPE of the value: an int needs %d, a double needs %f (or %.1f to control decimals). 3.3 is a double, 20 is an int.',
        'Line 3 has no warning but is wrong: its label says Power = V x I. Check which operator the code uses, and keep %.3f.'],
  walk='Wrong:  printf("%d V\\n", 3.3);  gives garbage because %d expects an int.\nRight:  printf("%.1f V\\n", 3.3);  gives 3.3 V\nPower = 3.3 V x 0.020 A = 0.066 W')
q('L1-04', inp='One integer C (degrees Celsius). Read it with scanf("%d", &c).',
  out='One line:  <C> C = <F> F\nwhere C is printed as an integer and F with exactly 1 decimal place, e.g. 100 C = 212.0 F\nFormat: "%d C = %.1f F\\n"',
  todo=['Read C as an int.', 'Compute F = C * 9.0 / 5 + 32. Use 9.0 (a double): with plain integers 9 / 5 is 1 in C and the answer is wrong.', 'Print with the format above.'],
  walk='Input 100:  F = 100 * 9.0 / 5 + 32 = 180 + 32 = 212\nOutput:  100 C = 212.0 F')
q('L1-05', inp='One integer count, 0..4095. Read it into a uint32_t (for example with scanf("%u", &count)).',
  out='One line:  mV = <millivolts>   (a whole number, printed with %u)',
  todo=['Read the count as uint32_t. The product count * 3300 reaches about 13.5 million, which does not fit in a 16-bit value.', 'Use integer arithmetic only: mV = count * 3300 / 4095. Integer division throws the fraction away (truncates).', 'Print mV with %u.'],
  walk='Input 2048:  2048 * 3300 = 6 758 400\n6 758 400 / 4095 = 1650.37... -> integer division keeps 1650\nOutput:  mV = 1650')
q('L1-06', inp='One integer n (it may be negative). Read it with scanf("%d", &n).',
  out='One line:  <n> is <SIGN> and <PARITY>\nSIGN is NEGATIVE, ZERO or POSITIVE.  PARITY is EVEN or ODD.\nFormat: "%d is %s and %s\\n"',
  todo=['Decide the sign: n < 0 is NEGATIVE, n == 0 is ZERO, otherwise POSITIVE.', 'Decide the parity: n is EVEN when n % 2 == 0. For ODD test n % 2 != 0, NOT n % 2 == 1: in C, -3 % 2 is -1.', 'Print both words on the same line.'],
  walk='Input 7:   7 is POSITIVE and ODD\nInput -3:  -3 is NEGATIVE and ODD   (-3 % 2 is -1, not 0, so it is odd)\nInput 0:   0 is ZERO and EVEN')
q('L1-07', inp='One integer s, the number of seconds (0 <= s <= 359999).',
  out='One line:  H:MM:SS  where H has no padding and MM and SS always have two digits.\nFormat: "%d:%02d:%02d\\n"',
  todo=['Hours = s / 3600 (integer division).', 'Minutes = (s % 3600) / 60.', 'Seconds = s % 60.', 'Print with %d:%02d:%02d. %02d pads a single digit with a leading zero.'],
  walk='Input 3725:\nhours = 3725 / 3600 = 1\nleft over = 3725 % 3600 = 125\nminutes = 125 / 60 = 2\nseconds = 3725 % 60 = 5\nOutput:  1:02:05')
q('L1-08', inp='A real number v (the cell voltage) and an integer flag (0 or 1) on one line, e.g. "3.2 0".',
  out='Line 1: exactly one of EMPTY, LOW, OK, OVERCHARGED\nLine 2 (only when flag is 1): Charger connected',
  todo=['v < 3.0  -> EMPTY', '3.0 <= v < 3.6  -> LOW', '3.6 <= v <= 4.2  -> OK', 'v > 4.2  -> OVERCHARGED', 'Boundaries: exactly 3.0 is LOW, exactly 3.6 is OK, exactly 4.2 is OK.', 'Then, only if the flag is 1, print a second line: Charger connected.'],
  walk='Input 3.2 0:  3.2 is at least 3.0 and below 3.6 -> LOW. Flag is 0 so there is no second line.\nInput 4.5 1:  4.5 is above 4.2 -> OVERCHARGED, then the flag is 1 so a second line follows:\nOVERCHARGED\nCharger connected')
q('L2-01', inp='Two integers on one line: port (0..255) then pin (0..7). Example: 129 3',
  out='Four lines (the spaces matter):\nset    : 0x<HH>\nclear  : 0x<HH>\ntoggle : 0x<HH>\nbit <pin> is ON   (or OFF)\n<HH> is two uppercase hex digits: printf("0x%02X"). Each of the first three results starts from the ORIGINAL port value.',
  todo=['Build a mask with one bit set: mask = 1 << pin.', 'SET the pin: port | mask.', 'CLEAR the pin: port & ~mask.', 'TOGGLE the pin: port ^ mask.', 'Was the pin ON? Test (port >> pin) & 1 on the original port.'],
  walk='Input 129 3:  129 = binary 1000 0001. pin 3 gives mask 0000 1000.\nset    = 1000 1001 = 0x89\nclear  = 1000 0001 = 0x81 (the bit was already 0)\ntoggle = 1000 1001 = 0x89\nbit 3 of 1000 0001 is 0, so:  bit 3 is OFF')
q('L2-02', inp='One integer 0..255: the status byte, in decimal.',
  out='Seven lines, with the spacing exactly like this:\nBUSY = <b>\nOVR  = <o>\nGAIN = <g>\nDRDY = <d>\nERR  = <e>\nPWR  = <p>\n<message>\nGAIN is 0..3; the other fields are 0 or 1. The message is one of: sensor fault / not ready / read data.',
  todo=['BUSY = bit 7: (s >> 7) & 1', 'OVR = bit 6: (s >> 6) & 1', 'GAIN = bits 5-4 (two bits): (s >> 4) & 3', 'DRDY = bit 2: (s >> 2) & 1', 'ERR = bit 1: (s >> 1) & 1', 'PWR = bit 0: s & 1', 'Message, checked in this order: ERR is 1 -> "sensor fault"; otherwise BUSY is 1 or DRDY is 0 -> "not ready"; otherwise "read data".'],
  walk='Input 183 = binary 1011 0111 (bit7 ... bit0).\nbit7=1 BUSY, bit6=0 OVR, bits5-4 = 11 so GAIN=3, bit3 unused, bit2=1 DRDY, bit1=1 ERR, bit0=1 PWR.\nERR is 1, so the message is "sensor fault".\nBUSY = 1\nOVR  = 0\nGAIN = 3\nDRDY = 1\nERR  = 1\nPWR  = 1\nsensor fault')
q('L2-03', inp='One integer n, 0..255.',
  out='One line with exactly 8 characters, each 0 or 1, most significant bit first, with no spaces. Example: 10001011',
  todo=['Loop bit from 7 down to 0.', 'For each bit print (n >> bit) & 1 with printf("%d", ...). Do not print a newline inside the loop.', 'Print one newline after the loop.', 'No arrays and no library functions: only shifts and masks.'],
  walk='Input 139 = 128 + 8 + 2 + 1.\nbit7=1 bit6=0 bit5=0 bit4=0 bit3=1 bit2=0 bit1=1 bit0=1\nOutput:  10001011')
q('L2-04', inp='Two real numbers on one line: R in ohms, then C in microfarads.',
  out='Line 1 (exactly, including the leading spaces):   "  t (s)   Vc (V)"\nThen 11 rows, one per time t = 0.0, 0.5, 1.0 ... 5.0, each printed with "%7.1f   %6.3f\\n" (t, then Vc)\nLast line: "tau = %.2f s\\n"',
  todo=['Include <math.h> for exp(). The maths library is already linked.', 'tau = R * C * 1e-6 (microfarads to farads), in seconds.', 'For k from 0 to 10: t = k * 0.5 and Vc = 5 * (1 - exp(-t / tau)).', 'Print the header, then each row, then the tau line.'],
  walk='Input 10000 100:  tau = 10000 * 100 * 1e-6 = 1.00 s\nRow t = 0.5:  Vc = 5 * (1 - exp(-0.5 / 1.00)) = 5 * (1 - 0.6065) = 1.967\nRow t = 0.0:  Vc = 5 * (1 - exp(0)) = 0.000\nThe last line is  tau = 1.00 s')
q('L2-05', inp='First n (1..50), then n real numbers, all separated by spaces or newlines.',
  out='Three lines:\nmin = %.2f at index %d\nmax = %.2f at index %d\nmean = %.3f\nIndices count from 0. If the min (or max) value appears several times, print the FIRST index.',
  todo=['Read n, then store the n values in an array of double.', 'Scan the array keeping the best-so-far min and max and the index where each was found. Replace only when strictly smaller / strictly larger, so a repeat keeps the first index.', 'mean = (sum of all values) / n.'],
  walk='Input 5 21.5 19.0 25.25 19.0 23.0\nindex:   0     1     2      3     4\nmin = 19.00, found first at index 1 (index 3 repeats it, ignored)\nmax = 25.25 at index 2\nsum = 107.75, mean = 107.75 / 5 = 21.550')
q('L2-06', inp='n (1..50), then the trip level T, then n current samples (real numbers).',
  out='Two lines:\nalarms = <count of samples strictly greater than T>\nfirst = <index of the first such sample, counting from 0, or -1 if there is none>',
  todo=['Read n and T, then loop over the n samples.', 'A sample is an alarm when it is STRICTLY greater than T (equal does not count).', 'Count the alarms. The first time you see one, remember its index; start that variable at -1.'],
  walk='Input 10 1.5  0.82 0.85 0.91 1.10 1.32 1.58 1.61 1.44 1.20 0.95\nindex 0..4 (0.82 ... 1.32) are all below 1.5.\nindex 5 = 1.58 > 1.5 (first alarm), index 6 = 1.61 > 1.5. The rest are below.\nalarms = 2\nfirst = 5')
q('L2-07', inp='No input. The platform adds its own main() after your code, so write ONLY the three functions (no main).',
  out='Printed by the supplied main (shown below), not by you:\nseries      = 3200.0 ohm\nparallel    = 687.5 ohm\n(R1+R2)||R3 = 1903.8 ohm\ndivider     = 3.837 V',
  todo=['Keep the three prototypes from the starter code and give each a body.', 'double series(double r1, double r2): return r1 + r2.', 'double parallel(double r1, double r2): return r1 * r2 / (r1 + r2).', 'double divider(double vin, double r_top, double r_bottom): return vin * r_bottom / (r_top + r_bottom).'],
  walk='main() calls series(1000, 2200) = 3200.\nparallel(1000, 2200) = 1000 * 2200 / 3200 = 687.5\nparallel(series(1000,2200), 4700) = 3200 * 4700 / 7900 = 1903.8\ndivider(12, 10000, 4700) = 12 * 4700 / 14700 = 3.837')
q('L2-08', inp='No input.',
  out='Exactly three lines:\n0x01 0x02 0x04 0x08 0x10 0x20 0x40 0x80\n3 2 1 0 launch\ntotal = 500 ohm',
  todo=['Run the program first and compare each printed line with the expected line. Each wrong line comes from one loop.', 'Line 1 should show eight masks (1 << 0 up to 1 << 7). Count how many times the loop actually runs.', 'Line 2 should count down 3 2 1 0 before "launch". Does the loop run for 0?', 'Line 3 should add five resistors of 100 ohm. Look at the end of the for line: a stray ; ends the loop with an empty body.', 'Change as little as possible: three small edits.'],
  walk='Bug 1: for (n = 0; n <= 8; ...) prints NINE masks (it also prints 0x100). Eight masks need n = 0..7.\nBug 2: for (i = 3; i > 0; ...) stops before 0, so "0" is missing. The condition must also allow 0.\nBug 3: for (...);  runs an empty loop five times, then adds 100 once, so total is 100, not 500.')
q('L2-09', inp='No input. The platform adds its own main() after your code, so write ONLY the three functions (no main).',
  out='Printed by the supplied main (shown below):\n100 C = 212.0 F\nin order: 1.5 4.0\nalarms = 2',
  todo=['Keep the prototypes: void c_to_f(double c, double *f); void order(double *a, double *b); void count_alarm(int *count);', 'c_to_f: store the result THROUGH the pointer: *f = c * 9.0 / 5.0 + 32;', 'order: if (*a > *b) swap the two values using a temporary variable, so that the smaller value ends up in *a.', 'count_alarm: add one to the caller\'s counter: *count = *count + 1;'],
  walk='main passes the ADDRESSES of its own variables (&f, &x, &y, &alarms), so your function changes the caller\'s copy.\nc_to_f(100, &f): *f = 100 * 9.0 / 5.0 + 32 = 212, main prints 100 C = 212.0 F\norder(&a, &b) with a = 4.0 and b = 1.5: 4.0 > 1.5, so they are swapped and main prints 1.5 4.0.\ncount_alarm called twice: alarms goes 0 -> 1 -> 2.')
q('L2-10', inp='One integer n, 1..9.',
  out='n lines. Row i contains the numbers 1 to i separated by single spaces, with NO trailing space, and a newline at the end of each row.',
  todo=['Outer loop: row i from 1 to n.', 'Inner loop: j from 1 to i, printing j. Print a space BEFORE every number except the first one in the row.', 'After the inner loop print a newline.'],
  walk='Input 4:\n1\n1 2\n1 2 3\n1 2 3 4')
q('L2-11', inp='alpha, then n (1..30), then n samples x0 x1 ... all separated by spaces or newlines. alpha and the samples are real numbers.',
  out='One line per sample, printed with "%2d  %5.2f  %5.3f\\n" giving: the step number (from 0), the sample x, the filtered value y.',
  todo=['Read alpha and n, then loop k from 0 to n - 1, reading one sample x each time.', 'Keep a variable y, starting at 0.', 'Update: y = y + alpha * (x - y).', 'Print k, x and the NEW y with the format above.'],
  walk='Input 0.25 4  1.2 0.8 1.2 0.8   (alpha = 0.25, n = 4)\nk=0: y = 0 + 0.25 * (1.2 - 0) = 0.300\nk=1: y = 0.300 + 0.25 * (0.8 - 0.300) = 0.425\nk=2: y = 0.425 + 0.25 * (1.2 - 0.425) = 0.619 (0.61875 rounded)\nk=3: y = 0.61875 + 0.25 * (0.8 - 0.61875) = 0.664')
q('L3-01', inp='One unsigned integer f (target frequency in Hz).',
  out='If f == 0 or f > 16000000:  frequency out of range\nIf a pair is found:  PSC = <psc>, ARR = <arr>, frequency = <hz> Hz   (hz printed with %.2f)\nOtherwise:  no exact PSC/ARR pair found',
  todo=['If f is 0 or above 16 000 000 print the out-of-range message and stop.', 'ticks = 16000000 / f (integer division).', 'Loop PSC from 0 to 65535. The first PSC where ticks % (PSC + 1) == 0 and ticks / (PSC + 1) - 1 <= 65535 wins: print it and stop searching.', 'ARR = ticks / (PSC + 1) - 1. Achieved frequency = 16000000.0 / ((PSC + 1) * (ARR + 1)), printed with %.2f.', 'If the loop ends without a match print the "no exact pair" message.'],
  walk='f = 1000:  ticks = 16 000 000 / 1000 = 16 000.  PSC = 0 divides it, ARR = 16000 / 1 - 1 = 15999 (<= 65535). Done.\nPSC = 0, ARR = 15999, frequency = 1000.00 Hz\nf = 1:  ticks = 16 000 000. PSC = 0 would need ARR = 15 999 999 (too big) ... the first PSC that works is 249: 16 000 000 / 250 = 64 000, ARR = 63 999.\nPSC = 249, ARR = 63999, frequency = 1.00 Hz')
q('L3-02', inp='No input. The platform adds its own main() after your code, so write ONLY the four functions (no main).',
  out='Printed by the supplied main (shown below):\nporta = 0x09\nportb = 0x71\nporta = 0x08\nrelay = 1, fan = 0',
  todo=['The port is passed by ADDRESS: uint8_t *port. Use *port to reach the register.', 'gpio_set: *port |= (1u << pin);', 'gpio_clear: *port &= ~(1u << pin);', 'gpio_toggle: *port ^= (1u << pin);', 'gpio_read: return (*port >> pin) & 1;   (returns 0 or 1)', 'Each function must touch only its own bit.'],
  walk='porta = 0x00. set bit 0 -> 0x01, set bit 3 -> 0x09. Printed: porta = 0x09\nportb = 0xF0 (1111 0000). clear bit 7 -> 0x70, toggle bit 0 -> 0x71. Printed: portb = 0x71\ntoggle bit 0 of porta: 0x09 -> 0x08. Printed: porta = 0x08\ngpio_read(&porta, 3) = 1 (0x08 has bit 3), gpio_read(&portb, 7) = 0 (0x71 has no bit 7).')
q('L3-03', inp='Five real numbers on one line, in this order: active_mA  active_ms  sleep_uA  period_ms  capacity_mAh.',
  out='Three lines:\nDuty cycle      : %.2f %%\nAverage current : %.4f mA\nBattery life    : %.1f hours (%.1f days)\n(%% prints a percent sign)',
  todo=['Read all five as double (not int, or the divisions truncate).', 'duty = active_ms / period_ms  (a fraction between 0 and 1). The printed percentage is duty * 100.', 'avg = active_mA * duty + (sleep_uA / 1000) * (1 - duty)   (sleep current converted from uA to mA)', 'hours = capacity_mAh / avg;  days = hours / 24.'],
  walk='Input 15 50 10 1000 2000\nduty = 50 / 1000 = 0.05 -> 5.00 %\navg = 15 * 0.05 + (10 / 1000) * 0.95 = 0.75 + 0.0095 = 0.7595 mA\nhours = 2000 / 0.7595 = 2633.3, days = 2633.3 / 24 = 109.7')
q('L3-04', inp='One integer: the starting battery voltage in millivolts.',
  out='One line per step, printed with "step %2d  v = %d mV  %s\\n" (step number from 1, the voltage AFTER the step, the state AFTER the step). Stop after the line that shows FULL.',
  todo=['Start with state IDLE and v = the input, step = 0.', 'Repeat: step++, then update by the CURRENT state: IDLE -> CHARGING if v < 4200, otherwise FULL (v unchanged). CHARGING -> add 50 to v, then FULL if v >= 4200, otherwise stay CHARGING.', 'Print the line after each update, using the NEW state name.', 'Stop when the state is FULL (that line is still printed).'],
  walk='Input 4100:\nstep 1: IDLE and 4100 < 4200 -> CHARGING, v stays 4100\nstep 2: CHARGING, v = 4150 (still < 4200) -> CHARGING\nstep 3: CHARGING, v = 4200 (>= 4200) -> FULL\nstep  1  v = 4100 mV  CHARGING\nstep  2  v = 4150 mV  CHARGING\nstep  3  v = 4200 mV  FULL\nInput 4300: step 1 is IDLE with v >= 4200, so it goes straight to FULL: one line only.')
q('L3-05', inp='One integer: the ADC count.',
  out='The temperature with one decimal place, a space, then C:  "%.1f C\\n"   e.g. 52.5 C\nOr, if the count is below 500 or above 3500:  out of range',
  todo=['Store the table in two arrays: counts {500, 1000, 1500, 2000, 2500, 3000, 3500} and temperatures {85, 60, 45, 35, 25, 15, 0}.', 'If the count is outside 500..3500 print "out of range" and stop.', 'Find i such that counts[i] <= count <= counts[i + 1].', 't = t0 + (t1 - t0) * (c - c0) / (c1 - c0) using double arithmetic (a plain-int division would truncate).'],
  walk='Input 1250: it lies between 1000 (60.0 C) and 1500 (45.0 C).\nt = 60 + (45 - 60) * (1250 - 1000) / (1500 - 1000) = 60 - 15 * 0.5 = 52.5\nOutput:  52.5 C\nA count exactly on a table point, such as 1000, gives that point: 60.0 C.')
q('L3-06', inp='n (1..30), then n real samples.',
  out='One line after each sample:  "avg = %.2f\\n"  (the average of the last 4 samples, or of all samples so far if fewer than 4 have arrived)',
  todo=['Declare double buf[4] and ints head = 0, count = 0, and keep the sum or recompute it.', 'For each new sample: buf[head] = x; head = (head + 1) % 4; if (count < 4) count++.', 'Average = (sum of the first count entries of buf) / count.', 'Print avg with %.2f.'],
  walk='Input 6  1 2 3 4 5 6\nafter 1: avg of {1} = 1.00\nafter 2: avg of {1,2} = 1.50\nafter 3: 2.00\nafter 4: avg of {1,2,3,4} = 2.50\nafter 5: 5 replaces the oldest (1), buffer holds {2,3,4,5}, avg = 3.50\nafter 6: 6 replaces 2, buffer {3,4,5,6}, avg = 4.50')
q('L3-07', inp='No input. The platform adds its own main() and its own sensor_raw() after your code, so write ONLY ts100_read.',
  out='Printed by the supplied main (shown below):\nrc=0 t=25.3\nrc=0 t=-40.0\nrc=0 t=125.0\nrc=-1 t=-999.0\nrc=-1 t=-999.0',
  todo=['Prototype: int ts100_read(double *temp);', 'Call sensor_raw() exactly ONCE and keep the result in a variable.', 'If raw < -400 or raw > 1250, return -1 WITHOUT writing to *temp.', 'Otherwise *temp = raw / 10.0 (use 10.0 so the division is not an integer division) and return 0.'],
  walk='main sets t = -999.0 before every call, so you can see whether you changed it.\nraw 253 is in range: *temp = 25.3, return 0 -> rc=0 t=25.3\nraw -400 and raw 1250 are the limits and are valid: -40.0 and 125.0.\nraw 1251 and raw -32768 are out of range: return -1 and t stays -999.0.')
q('L3-08', inp='No input. The platform adds its own main() after your code, so write ONLY the three functions (no main).',
  out='Printed by the supplied main (shown below):\n120 1\n10 0\n6',
  todo=['unsigned long factorial(unsigned n): start result = 1; loop i from 2 to n multiplying result by i; return result (0! and 1! are 1).', 'int sum_to(int n): add 1 + 2 + ... + n with a for loop; return 0 when n <= 0.', 'int count_bits(unsigned char v): loop while v is not 0, add (v & 1) to a counter, then shift v right by one.', 'No function may call itself.'],
  walk='factorial(5) = 2*3*4*5 = 120 and factorial(0) = 1  ->  120 1\nsum_to(4) = 1+2+3+4 = 10 and sum_to(0) = 0  ->  10 0\ncount_bits(0xB7): 0xB7 = 1011 0111, which has six 1 bits  ->  6')
q('L3-09', inp='n (1..20), then n integers.',
  out='Line 1: the sorted values, smallest first, separated by single spaces (no trailing space)\nLine 2: median = %.1f\nFor odd n the median is the middle value; for even n it is the mean of the two middle values.',
  todo=['Store the n integers in an array.', 'Sort ascending with your own bubble sort: repeat passes, swapping neighbours that are out of order.', 'Print the sorted list on one line.', 'Median: odd n -> a[n / 2]; even n -> (a[n / 2 - 1] + a[n / 2]) / 2.0 (use 2.0).'],
  walk='Input 5  9 2 7 4 1  -> sorted 1 2 4 7 9; the middle value (index 2) is 4  ->  median = 4.0\nInput 4  4 1 3 2  -> sorted 1 2 3 4; middle values 2 and 3  ->  median = 2.5')
q('L3-10', inp='One integer n, 1..1000000.',
  out='Three lines:\ndigit sum = <sum of the digits>\nreversed = <the digits in reverse order, as a number>\n<prime>  or  <not prime>   (exactly the text "prime" or "not prime")',
  todo=['Digit sum and reverse: repeat while m > 0: d = m % 10; sum += d; rev = rev * 10 + d; m /= 10.', 'Leading zeros of the reversed number vanish naturally, because it is stored as a number.', 'Prime test: n < 2 is not prime. Otherwise try every i from 2 while i * i <= n; if n % i == 0 it is not prime.', 'Note: 1 is not prime.'],
  walk='Input 1234:  digits 4,3,2,1 -> sum 1+2+3+4 = 10; reversed 4321; 1234 is even, so not prime.\ndigit sum = 10\nreversed = 4321\nnot prime\nInput 1200: sum = 3, reversed = 0021 -> 21, not prime.\nInput 7: sum = 7, reversed = 7, prime.')

d = json.load(open(path, encoding='utf8'))
n = 0
for x in d:
    o = C.get(x['id'])
    if o:
        x.update(o)
        n += 1
json.dump(d, open(path, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('updated', n, 'of', len(d), 'questions; missing:', [x['id'] for x in d if x['id'] not in C])
