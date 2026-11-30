/* A tiny embedded resource table, like the byte arrays emitted for Pandoc. */
volatile const unsigned short pandoc_units[] = { 1, 3, 7, 0x6587 };
unsigned short pandoc_last(void) { return pandoc_units[3]; }
volatile const unsigned short *pandoc_tail(void) { return pandoc_units + 2; }
