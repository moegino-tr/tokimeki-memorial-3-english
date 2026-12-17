"""PS2 text routines for the Japanese SLPM-65080, linked at 0x1d7300.

These are the English patch's own little-endian instructions. The addresses
in the comments include branch delay slots. The disc builder needs no cross
assembler. The native checks exercise both the ordinary game and English
paths using the bytes read back from the finished disc.
"""

CODE = (
    # Script printer. Both callers saved ra on their stack.
    0x0c075e2e,  # 1d7300  jal 1d78b8 <dialogue>
    0x02002825,  # 1d7304  move a1,s0
    0xae220000,  # 1d7308  sw v0,0(s1)
    0x080c3bc5,  # 1d730c  j 30ef14
    0x24020002,  # 1d7310  li v0,2

    # Menu copy. The destination advances by the actual character count.
    0x0c075cca,  # 1d7314  jal 1d7328 <emit>
    0x02202025,  # 1d7318  move a0,s1
    0x08075d4a,  # 1d731c  j 1d7528 <menu_result>
    0x92080000,  # 1d7320  lbu t0,0(s0)
    0x00000000,  # 1d7324  nop

    # emit(a0=output, a1=input) returns the next free byte.
    0x90a80000,  # 1d7328  lbu t0,0(a1)
    0x90a90001,  # 1d732c  lbu t1,1(a1)
    0x250aff60,  # 1d7330  addiu t2,t0,-160
    0x2d4b002e,  # 1d7334  sltiu t3,t2,46
    0x11600007,  # 1d7338  beqz t3,1d7358 <more>
    0x00801025,  # 1d733c  move v0,a0
    0x000a4040,  # 1d7340  sll t0,t2,0x1
    0x000951c2,  # 1d7344  srl t2,t1,0x7
    0x010a4025,  # 1d7348  or t0,t0,t2
    0x25080020,  # 1d734c  addiu t0,t0,32
    0x1000000b,  # 1d7350  b 1d7380 <pair>
    0x3129007f,  # 1d7354  andi t1,t1,0x7f
    0x250aff31,  # 1d7358  addiu t2,t0,-207
    0x2d4b0011,  # 1d735c  sltiu t3,t2,17
    0x1560000c,  # 1d7360  bnez t3,1d7394 <expand>
    0x250bff32,  # 1d7364  addiu t3,t0,-206
    0x15600005,  # 1d7368  bnez t3,1d7380 <pair>
    0x2d2a0020,  # 1d736c  sltiu t2,t1,32
    0x15400013,  # 1d7370  bnez t2,1d73c0 <done>
    0x00000000,  # 1d7374  nop
    0x10000003,  # 1d7378  b 1d7388 <last>
    0x00000000,  # 1d737c  nop

    # Regular Japanese text, private icons and pairs of English letters.
    0xa0480000,  # 1d7380  sb t0,0(v0)
    0x24420001,  # 1d7384  addiu v0,v0,1
    0xa0490000,  # 1d7388  sb t1,0(v0)
    0x03e00008,  # 1d738c  jr ra
    0x24420001,  # 1d7390  addiu v0,v0,1

    # CF01..DEFF give a halfword offset into the English word list.
    0x000a5200,  # 1d7394  sll t2,t2,0x8
    0x01495025,  # 1d7398  or t2,t2,t1
    0x000a5040,  # 1d739c  sll t2,t2,0x1
    0x3c0b001d,  # 1d73a0  lui t3,0x1d
    0x014b5021,  # 1d73a4  addu t2,t2,t3
    0x91485000,  # 1d73a8  lbu t0,20480(t2)
    0x11000004,  # 1d73ac  beqz t0,1d73c0 <done>
    0x254a0001,  # 1d73b0  addiu t2,t2,1
    0xa0480000,  # 1d73b4  sb t0,0(v0)
    0x1000fffb,  # 1d73b8  b 1d73a8 <copy_word>
    0x24420001,  # 1d73bc  addiu v0,v0,1
    0x03e00008,  # 1d73c0  jr ra
    0x00000000,  # 1d73c4  nop

    # A script name command is still evaluated by the game. Look at the
    # following text only on the inline path, with its constant expression.
    0x8e480000,  # 1d73c8  lw t0,0(s2)
    0x91090000,  # 1d73cc  lbu t1,0(t0)
    0x2529ffe5,  # 1d73d0  addiu t1,t1,-27
    0x15200052,  # 1d73d4  bnez t1,1d7520 <original>
    0x91090001,  # 1d73d8  lbu t1,1(t0)
    0x2529ffdf,  # 1d73dc  addiu t1,t1,-33
    0x1520004f,  # 1d73e0  bnez t1,1d7520 <original>
    0x25080004,  # 1d73e4  addiu t0,t0,4
    0x100000f3,  # 1d73e8  b 1d77b8 <name_expression>
    0x00003025,  # 1d73ec  move a2,zero

    # For a menu the expression has already been consumed. The output is
    # full-width characters instead of a pair of script tokens.
    # Some direct addresses read better with a pronoun in English. After
    # evaluating the name, CE 1F returns an empty menu string. The normal
    # pair decoder consumes the silent tag. Inline dialogue is unaffected.
    0x8a080003,  # 1d73f0  lwl t0,3(s0)
    0x9a080000,  # 1d73f4  lwr t0,0(s0)
    0x3108ffff,  # 1d73f8  andi t0,t0,0xffff
    0x39081fce,  # 1d73fc  xori t0,t0,0x1fce
    0x11000045,  # 1d7400  beqz t0,1d7518 <name_end>
    0x02004025,  # 1d7404  move t0,s0
    0x24060001,  # 1d7408  li a2,1
    0x248affc3,  # 1d740c  addiu t2,a0,-61
    0x2d4b000a,  # 1d7410  sltiu t3,t2,10
    0x11600042,  # 1d7414  beqz t3,1d7520 <original>
    0x91090000,  # 1d7418  lbu t1,0(t0)
    0x252bff60,  # 1d741c  addiu t3,t1,-160
    0x2d6b0040,  # 1d7420  sltiu t3,t3,64
    0x1560000a,  # 1d7424  bnez t3,1d7450 <english>
    0x2529ff7f,  # 1d7428  addiu t1,t1,-129
    0x1520003c,  # 1d742c  bnez t1,1d7520 <original>
    0x91090001,  # 1d7430  lbu t1,1(t0)
    0x2529ffba,  # 1d7434  addiu t1,t1,-70
    0x15200039,  # 1d7438  bnez t1,1d7520 <original>
    0x00000000,  # 1d743c  nop
    0x14c00003,  # 1d7440  bnez a2,1d7450 <english>
    0x24060001,  # 1d7444  li a2,1

    # A full-width confirmation can occupy 31 bytes including the NUL.
    # Use the 40 unused bytes between .lit4 and .sdata in the RW segment,
    # keeping both original 16-byte scratch buffers intact.
    0x3c050061,  # 1d7448  lui a1,0x61
    0x24a52ad8,  # 1d744c  addiu a1,a1,10968

    # Same flags as 0x256d08. Family and given names index two tables of ten.
    # Nicknames have eight alternatives for each of the eight girls.
    0x3c080094,  # 1d7450  lui t0,0x94
    0x010a4021,  # 1d7454  addu t0,t0,t2
    0x9109804d,  # 1d7458  lbu t1,-32691(t0)
    0x00a01025,  # 1d745c  move v0,a1
    0x312c0007,  # 1d7460  andi t4,t1,0x7
    0x31280010,  # 1d7464  andi t0,t1,0x10
    0x15000008,  # 1d7468  bnez t0,1d748c <nick>
    0x2d4b0008,  # 1d746c  sltiu t3,t2,8
    0x31280008,  # 1d7470  andi t0,t1,0x8
    0x55000003,  # 1d7474  bnezl t0,1d7484 <two>
    0x254a000a,  # 1d7478  addiu t2,t2,10
    0x11600007,  # 1d747c  beqz t3,1d749c <one>
    0x00000000,  # 1d7480  nop
    0x10000006,  # 1d7484  b 1d74a0 <lookup>
    0x258c0054,  # 1d7488  addiu t4,t4,84
    0x11600024,  # 1d748c  beqz t3,1d7520 <original>
    0x000a50c0,  # 1d7490  sll t2,t2,0x3
    0x014c5021,  # 1d7494  addu t2,t2,t4
    0x254a0014,  # 1d7498  addiu t2,t2,20
    0x00006025,  # 1d749c  move t4,zero
    0x000a5040,  # 1d74a0  sll t2,t2,0x1
    0x3c0b001d,  # 1d74a4  lui t3,0x1d
    0x014b4021,  # 1d74a8  addu t0,t2,t3
    0x91097200,  # 1d74ac  lbu t1,29184(t0)
    0x11200019,  # 1d74b0  beqz t1,1d7518 <name_end>
    0x910a7201,  # 1d74b4  lbu t2,29185(t0)
    0x54c00005,  # 1d74b8  bnezl a2,1d74d0 <menu_word>
    0x2529ff31,  # 1d74bc  addiu t1,t1,-207
    0xa0a90000,  # 1d74c0  sb t1,0(a1)
    0xa0aa0001,  # 1d74c4  sb t2,1(a1)
    0x10000010,  # 1d74c8  b 1d750c <next_name>
    0x24a50002,  # 1d74cc  addiu a1,a1,2
    0x00094a00,  # 1d74d0  sll t1,t1,0x8
    0x012a4825,  # 1d74d4  or t1,t1,t2
    0x00094840,  # 1d74d8  sll t1,t1,0x1
    0x012b4021,  # 1d74dc  addu t0,t1,t3
    0x91095000,  # 1d74e0  lbu t1,20480(t0)
    0x11200009,  # 1d74e4  beqz t1,1d750c <next_name>
    0x25080001,  # 1d74e8  addiu t0,t0,1
    0x00094840,  # 1d74ec  sll t1,t1,0x1
    0x012b4821,  # 1d74f0  addu t1,t1,t3
    0x952977c0,  # 1d74f4  lhu t1,30656(t1)
    0xa0a90000,  # 1d74f8  sb t1,0(a1)
    0x00094a02,  # 1d74fc  srl t1,t1,0x8
    0xa0a90001,  # 1d7500  sb t1,1(a1)
    0x1000fff6,  # 1d7504  b 1d74e0 <menu_loop>
    0x24a50002,  # 1d7508  addiu a1,a1,2
    0x01805025,  # 1d750c  move t2,t4
    0x1540ffe3,  # 1d7510  bnez t2,1d74a0 <lookup>
    0x00006025,  # 1d7514  move t4,zero
    0x03e00008,  # 1d7518  jr ra
    0xa0a00000,  # 1d751c  sb zero,0(a1)
    0x08095b88,  # 1d7520  j 256e20
    0x00000000,  # 1d7524  nop

    # Choice boxes stop at an ASCII byte. Widen only English words, from
    # right to left so the conversion can use the same memory.
    0x2508ff60,  # 1d7528  addiu t0,t0,-160
    0x2d080040,  # 1d752c  sltiu t0,t0,64
    0x11000010,  # 1d7530  beqz t0,1d7574 <resume>
    0x00404825,  # 1d7534  move t1,v0
    0x01315023,  # 1d7538  subu t2,t1,s1
    0x1140000d,  # 1d753c  beqz t2,1d7574 <resume>
    0x004a1021,  # 1d7540  addu v0,v0,t2
    0x00405025,  # 1d7544  move t2,v0
    0x3c0b001d,  # 1d7548  lui t3,0x1d
    0x9128ffff,  # 1d754c  lbu t0,-1(t1)
    0x2529ffff,  # 1d7550  addiu t1,t1,-1
    0x00084040,  # 1d7554  sll t0,t0,0x1
    0x010b4021,  # 1d7558  addu t0,t0,t3
    0x950877c0,  # 1d755c  lhu t0,30656(t0)
    0xa148fffe,  # 1d7560  sb t0,-2(t2)
    0x00084202,  # 1d7564  srl t0,t0,0x8
    0xa148ffff,  # 1d7568  sb t0,-1(t2)
    0x1531fff7,  # 1d756c  bne t1,s1,1d754c <widen>
    0x254afffe,  # 1d7570  addiu t2,t2,-2
    0x00408825,  # 1d7574  move s1,v0
    0x080959ea,  # 1d7578  j 2567a8
    0x26100002,  # 1d757c  addiu s0,s0,2

    # The calendar has three 21-byte rows. Copy an ASCII given name so
    # the calendar can append " (date)" or "'s birthday" in the same row.
    0x2488ffff,  # 1d7580  addiu t0,a0,-1
    0x2d09000a,  # 1d7584  sltiu t1,t0,10
    0x15200003,  # 1d7588  bnez t1,1d7598 <calendar_name>
    0x00084040,  # 1d758c  sll t0,t0,0x1
    0x08095b42,  # 1d7590  j 256d08
    0x00000000,  # 1d7594  nop
    0x3c09001d,  # 1d7598  lui t1,0x1d
    0x01284021,  # 1d759c  addu t0,t1,t0
    0x910a7214,  # 1d75a0  lbu t2,29204(t0)
    0x91087215,  # 1d75a4  lbu t0,29205(t0)
    0x254aff31,  # 1d75a8  addiu t2,t2,-207
    0x000a5200,  # 1d75ac  sll t2,t2,0x8
    0x010a4025,  # 1d75b0  or t0,t0,t2
    0x00084040,  # 1d75b4  sll t0,t0,0x1
    0x01094021,  # 1d75b8  addu t0,t0,t1
    0x00a01025,  # 1d75bc  move v0,a1
    0x91095000,  # 1d75c0  lbu t1,20480(t0)
    0x25080001,  # 1d75c4  addiu t0,t0,1
    0xa0a90000,  # 1d75c8  sb t1,0(a1)
    0x1520fffc,  # 1d75cc  bnez t1,1d75c0 <calendar_letter>
    0x24a50001,  # 1d75d0  addiu a1,a1,1
    0x03e00008,  # 1d75d4  jr ra
    0x00000000,  # 1d75d8  nop
    0x00000000,  # 1d75dc  nop

    # Keep the unknown-speaker condition. In school scenes it can return
    # a generic gender label in place of question marks.
    0x2e280010,  # 1d75e0  sltiu t0,s1,16
    0x1500000a,  # 1d75e4  bnez t0,1d7610 <student_end>
    0x00000000,  # 1d75e8  nop
    0x8e480000,  # 1d75ec  lw t0,0(s2)
    0x91080002,  # 1d75f0  lbu t0,2(t0)
    0x390800ad,  # 1d75f4  xori t0,t0,0xad
    0x15000005,  # 1d75f8  bnez t0,1d7610 <student_end>
    0x2e280030,  # 1d75fc  sltiu t0,s1,48
    0x3c10001d,  # 1d7600  lui s0,0x1d
    0x15000002,  # 1d7604  bnez t0,1d7610 <student_end>
    0x261072c0,  # 1d7608  addiu s0,s0,29376
    0x26100008,  # 1d760c  addiu s0,s0,8
    0x08095aef,  # 1d7610  j 256bbc
    0x00000000,  # 1d7614  nop
    0x00000000,  # 1d7618  nop
    0x00000000,  # 1d761c  nop

    # 0x249d58 hides the current choice when asking to change a nickname.
    # Compare the same full-width forms used by the new English menu without
    # the Japanese brackets. Retain the original for unmarked scripts.
    0x92280002,  # 1d7620  lbu t0,2(s1)
    0x39080081,  # 1d7624  xori t0,t0,0x81
    0x15000003,  # 1d7628  bnez t0,1d7638 <compare_english>
    0x248affff,  # 1d762c  addiu t2,a0,-1
    0x08095b42,  # 1d7630  j 256d08
    0x00000000,  # 1d7634  nop
    0x02802825,  # 1d7638  move a1,s4
    0x1000ff84,  # 1d763c  b 1d7450 <english>
    0x24060001,  # 1d7640  li a2,1
    0x92280002,  # 1d7644  lbu t0,2(s1)
    0x39080081,  # 1d7648  xori t0,t0,0x81
    0x15000003,  # 1d764c  bnez t0,1d765c <no_brackets>
    0x00000000,  # 1d7650  nop
    0x080abbdb,  # 1d7654  j 2aef6c
    0x00000000,  # 1d7658  nop
    0x03e00008,  # 1d765c  jr ra
    0x00000000,  # 1d7660  nop
    0x00000000,  # 1d7664  nop
    0x00000000,  # 1d7668  nop
    0x00000000,  # 1d766c  nop

    # Multiple columns in the choice window leave as few as eight wide
    # glyphs per entry. Retain the original two-byte cells for positioning,
    # but print their English letters in the narrow dialogue font.
    0x2ee80002,  # 1d7670  sltiu t0,s7,2
    0x1500001a,  # 1d7674  bnez t0,1d76e0 <send_menu>
    0x00804025,  # 1d7678  move t0,a0
    0x3c09001d,  # 1d767c  lui t1,0x1d
    0x910a0000,  # 1d7680  lbu t2,0(t0)
    0x314b0080,  # 1d7684  andi t3,t2,0x80
    0x11600015,  # 1d7688  beqz t3,1d76e0 <send_menu>
    0x240c0020,  # 1d768c  li t4,32
    0x910a0001,  # 1d7690  lbu t2,1(t0)
    0x910b0000,  # 1d7694  lbu t3,0(t0)
    0x000a5200,  # 1d7698  sll t2,t2,0x8
    0x014b5025,  # 1d769c  or t2,t2,t3
    0x000c6840,  # 1d76a0  sll t5,t4,0x1
    0x01a96821,  # 1d76a4  addu t5,t5,t1
    0x95ad77c0,  # 1d76a8  lhu t5,30656(t5)
    0x114d0006,  # 1d76ac  beq t2,t5,1d76c8 <column_letter>
    0x258c0001,  # 1d76b0  addiu t4,t4,1
    0x2d8e007b,  # 1d76b4  sltiu t6,t4,123
    0x15c0fff9,  # 1d76b8  bnez t6,1d76a0 <column_find>
    0x00000000,  # 1d76bc  nop
    0x10000005,  # 1d76c0  b 1d76d8 <column_next>
    0x00000000,  # 1d76c4  nop
    0x240a00ce,  # 1d76c8  li t2,206
    0x258cffff,  # 1d76cc  addiu t4,t4,-1
    0xa10a0000,  # 1d76d0  sb t2,0(t0)
    0xa10c0001,  # 1d76d4  sb t4,1(t0)
    0x1000ffe9,  # 1d76d8  b 1d7680 <column_cell>
    0x25080002,  # 1d76dc  addiu t0,t0,2
    0x080c3ab0,  # 1d76e0  j 30eac0
    0x00000000,  # 1d76e4  nop
    0x00000000,  # 1d76e8  nop
    0x00000000,  # 1d76ec  nop

    # Multi-column choices count both an English letter and a space as
    # half a Japanese cell. Fill to the precise byte offset, including odd
    # columns. Keep the game's positioning for every single-column menu.
    0x2c880018,  # 1d76f0  sltiu t0,a0,24
    0x1100001b,  # 1d76f4  beqz t0,1d7764 <old_place>
    0x00000000,  # 1d76f8  nop
    0x00000000,  # 1d76fc  nop
    0x2ee80002,  # 1d7700  sltiu t0,s7,2
    0x15000017,  # 1d7704  bnez t0,1d7764 <old_place>
    0x3c0800ae,  # 1d7708  lui t0,0xae
    0x250877d0,  # 1d770c  addiu t0,t0,30672

    # Reset the line counter per option to avoid wrapping long names in
    # the third column. The byte pointer below sets the actual indent.
    0xa1000e08,  # 1d7710  sb zero,3592(t0)
    0xa1050e09,  # 1d7714  sb a1,3593(t0)
    0x00054840,  # 1d7718  sll t1,a1,0x1
    0x01254821,  # 1d771c  addu t1,t1,a1
    0x00094980,  # 1d7720  sll t1,t1,0x6
    0x01284821,  # 1d7724  addu t1,t1,t0
    0x25290004,  # 1d7728  addiu t1,t1,4
    0x00045040,  # 1d772c  sll t2,a0,0x1
    0x01495021,  # 1d7730  addu t2,t2,t1
    0xad0a0d84,  # 1d7734  sw t2,3460(t0)
    0x11490008,  # 1d7738  beq t2,t1,1d775c <column_ready>
    0x240b0020,  # 1d773c  li t3,32
    0x912c0000,  # 1d7740  lbu t4,0(t1)
    0x15800002,  # 1d7744  bnez t4,1d7750 <column_used>
    0x00000000,  # 1d7748  nop
    0xa12b0000,  # 1d774c  sb t3,0(t1)
    0x25290001,  # 1d7750  addiu t1,t1,1
    0x152afffa,  # 1d7754  bne t1,t2,1d7740 <column_space>
    0x00000000,  # 1d7758  nop
    0x03e00008,  # 1d775c  jr ra
    0x00000000,  # 1d7760  nop
    0x080c37ec,  # 1d7764  j 30dfb0
    0x00000000,  # 1d7768  nop
    0x00000000,  # 1d776c  nop

    # The floating hand normally covers the next column of names. Suppress
    # only its draw call when the first entry is an English grid selection.
    # The game's moving highlight and controller input remain unchanged.
    0x3c080090,  # 1d7770  lui t0,0x90
    0x91097070,  # 1d7774  lbu t1,28784(t0)
    0x2529ffaf,  # 1d7778  addiu t1,t1,-81
    0x2d290009,  # 1d777c  sltiu t1,t1,9
    0x1120000b,  # 1d7780  beqz t1,1d77b0 <normal_cursor>
    0x95097068,  # 1d7784  lhu t1,28776(t0)
    0x2529ffe4,  # 1d7788  addiu t1,t1,-28
    0x15200008,  # 1d778c  bnez t1,1d77b0 <normal_cursor>
    0x9509706c,  # 1d7790  lhu t1,28780(t0)
    0x2529ff40,  # 1d7794  addiu t1,t1,-192
    0x11200003,  # 1d7798  beqz t1,1d77a8 <no_cursor>
    0x2529ffa0,  # 1d779c  addiu t1,t1,-96
    0x15200003,  # 1d77a0  bnez t1,1d77b0 <normal_cursor>
    0x00000000,  # 1d77a4  nop
    0x03e00008,  # 1d77a8  jr ra
    0x00000000,  # 1d77ac  nop
    0x080828d2,  # 1d77b0  j 20a348
    0x27bdfe80,  # 1d77b4  addiu sp,sp,-384

    # One rumor names a girl using the expression "variable 2 + 60".
    # Skip that expression before testing the language of the line.
    0x9109fffe,  # 1d77b8  lbu t1,-2(t0)
    0x39290002,  # 1d77bc  xori t1,t1,0x2
    0x15200006,  # 1d77c0  bnez t1,1d77dc <name_tag>
    0x3c0b003c,  # 1d77c4  lui t3,0x3c
    0x89090002,  # 1d77c8  lwl t1,2(t0)
    0x9909ffff,  # 1d77cc  lwr t1,-1(t0)
    0x356b2101,  # 1d77d0  ori t3,t3,0x2101
    0x512b0001,  # 1d77d4  beql t1,t3,1d77dc <name_tag>
    0x25080003,  # 1d77d8  addiu t0,t0,3

    # A line break starts a continuation. An icon may end the entire
    # message, so check the pair immediately before the fixed name command.
    # The branch-likely delay slots change the pointer only on a match.
    0x91090000,  # 1d77dc  lbu t1,0(t0)
    0x392b000d,  # 1d77e0  xori t3,t1,0xd
    0x5160ff09,  # 1d77e4  beqzl t3,1d740c <name>
    0x25080001,  # 1d77e8  addiu t0,t0,1
    0x392b00f0,  # 1d77ec  xori t3,t1,0xf0
    0x5160ff06,  # 1d77f0  beqzl t3,1d740c <name>
    0x2508fff9,  # 1d77f4  addiu t0,t0,-7
    0x1000ff04,  # 1d77f8  b 1d740c <name>
    0x00000000,  # 1d77fc  nop
)

DECODER = (
    # Stock ATP or English extension? 01 00 00 is an empty ATP stream.
    0x24e8ffff,  # 1d7000  addiu t0,a3,-1
    0x15000007,  # 1d7004  bnez t0,1d7024 <ordinary>
    0x00a04825,  # 1d7008  move t1,a1
    0x88880003,  # 1d700c  lwl t0,3(a0)
    0x98880000,  # 1d7010  lwr t0,0(a0)
    0x3c0a7e00,  # 1d7014  lui t2,0x7e00
    0x354a0001,  # 1d7018  ori t2,t2,0x1
    0x110a0003,  # 1d701c  beq t0,t2,1d702c <extended>
    0x00000000,  # 1d7020  nop
    0x0807a4f7,  # 1d7024  j 1e93dc <__bss_start+0x21dc>
    0x24840001,  # 1d7028  addiu a0,a0,1

    # Only extension streams use this stack frame. Keep the model local.
    0x27bdf7f0,  # 1d702c  addiu sp,sp,-2064
    0xffbf0800,  # 1d7030  sd ra,2048(sp)
    0xafa50808,  # 1d7034  sw a1,2056(sp)
    0x8c990004,  # 1d7038  lw t9,4(a0)
    0x0325c821,  # 1d703c  addu t9,t9,a1
    0x24840008,  # 1d7040  addiu a0,a0,8
    0x24020800,  # 1d7044  li v0,2048
    0x03a04825,  # 1d7048  move t1,sp
    0x27aa0800,  # 1d704c  addiu t2,sp,2048
    0xa5220000,  # 1d7050  sh v0,0(t1)
    0x25290002,  # 1d7054  addiu t1,t1,2
    0x152afffd,  # 1d7058  bne t1,t2,1d7050 <init>
    0x00004025,  # 1d705c  move t0,zero
    0x2409ffff,  # 1d7060  li t1,-1
    0x00005025,  # 1d7064  move t2,zero
    0x240b0004,  # 1d7068  li t3,4
    0x908c0000,  # 1d706c  lbu t4,0(a0)
    0x000a5200,  # 1d7070  sll t2,t2,0x8
    0x256bffff,  # 1d7074  addiu t3,t3,-1
    0x014c5025,  # 1d7078  or t2,t2,t4
    0x1560fffb,  # 1d707c  bnez t3,1d706c <seed>
    0x24840001,  # 1d7080  addiu a0,a0,1
    0x00001825,  # 1d7084  move v1,zero
    0x10000024,  # 1d7088  b 1d711c <token>
    0x00003025,  # 1d708c  move a2,zero

    # Literal tree depends on whether the previous byte was a high lead.
    0x00033240,  # 1d7090  sll a2,v1,0x9
    0x24c60200,  # 1d7094  addiu a2,a2,512
    0x0c075c55,  # 1d7098  jal 1d7154 <tree>
    0x24070008,  # 1d709c  li a3,8
    0xa0a20000,  # 1d70a0  sb v0,0(a1)
    0x24a50001,  # 1d70a4  addiu a1,a1,1
    0x10000019,  # 1d70a8  b 1d7110 <advance>
    0x00003025,  # 1d70ac  move a2,zero

    # Length and distance each have four prefix bits, then low bits.
    0x24060010,  # 1d70b0  li a2,16
    0x0c075c55,  # 1d70b4  jal 1d7154 <tree>
    0x24070004,  # 1d70b8  li a3,4
    0x3047000f,  # 1d70bc  andi a3,v0,0xf
    0x0c075c55,  # 1d70c0  jal 1d7154 <tree>
    0x24060600,  # 1d70c4  li a2,1536
    0x24580001,  # 1d70c8  addiu t8,v0,1
    0x2c460003,  # 1d70cc  sltiu a2,v0,3
    0x00063180,  # 1d70d0  sll a2,a2,0x6
    0x24c6ff80,  # 1d70d4  addiu a2,a2,-128
    0x00063023,  # 1d70d8  negu a2,a2
    0x0c075c55,  # 1d70dc  jal 1d7154 <tree>
    0x24070004,  # 1d70e0  li a3,4
    0x3047000f,  # 1d70e4  andi a3,v0,0xf
    0x0c075c55,  # 1d70e8  jal 1d7154 <tree>
    0x24060600,  # 1d70ec  li a2,1536
    0x00a21023,  # 1d70f0  subu v0,a1,v0
    0x904c0000,  # 1d70f4  lbu t4,0(v0)
    0x24420001,  # 1d70f8  addiu v0,v0,1
    0x2718ffff,  # 1d70fc  addiu t8,t8,-1
    0xa0ac0000,  # 1d7100  sb t4,0(a1)
    0x1700fffb,  # 1d7104  bnez t8,1d70f4 <copy>
    0x24a50001,  # 1d7108  addiu a1,a1,1
    0x24060004,  # 1d710c  li a2,4
    0x90a3ffff,  # 1d7110  lbu v1,-1(a1)
    0x2c6300a0,  # 1d7114  sltiu v1,v1,160
    0x38630001,  # 1d7118  xori v1,v1,0x1
    0x10b90008,  # 1d711c  beq a1,t9,1d7140 <finish>
    0x00000000,  # 1d7120  nop
    0x0c075c55,  # 1d7124  jal 1d7154 <tree>
    0x24070001,  # 1d7128  li a3,1
    0x2442fffe,  # 1d712c  addiu v0,v0,-2
    0x1440ffdf,  # 1d7130  bnez v0,1d70b0 <match>
    0x00000000,  # 1d7134  nop
    0x1000ffd5,  # 1d7138  b 1d7090 <literal>
    0x00000000,  # 1d713c  nop
    0xdfbf0800,  # 1d7140  ld ra,2048(sp)
    0x8fa20808,  # 1d7144  lw v0,2056(sp)
    0x27bd0810,  # 1d7148  addiu sp,sp,2064
    0x03e00008,  # 1d714c  jr ra
    0x00a21023,  # 1d7150  subu v0,a1,v0

    # Decode a binary tree, returning its implicit leading one as well.
    0x24020001,  # 1d7154  li v0,1
    0x10e00027,  # 1d7158  beqz a3,1d71f8 <leave>
    0x00dd3021,  # 1d715c  addu a2,a2,sp
    0x304b00ff,  # 1d7160  andi t3,v0,0xff
    0x000b5840,  # 1d7164  sll t3,t3,0x1
    0x01665821,  # 1d7168  addu t3,t3,a2
    0x956c0000,  # 1d716c  lhu t4,0(t3)
    0x01286823,  # 1d7170  subu t5,t1,t0
    0x000d6b02,  # 1d7174  srl t5,t5,0xc
    0x01ac0019,  # 1d7178  multu t5,t4
    0x00021040,  # 1d717c  sll v0,v0,0x1
    0x24e7ffff,  # 1d7180  addiu a3,a3,-1
    0x00006812,  # 1d7184  mflo t5
    0x01a86821,  # 1d7188  addu t5,t5,t0
    0x01aa702b,  # 1d718c  sltu t6,t5,t2
    0x11c00005,  # 1d7190  beqz t6,1d71a8 <zero>
    0x000c7142,  # 1d7194  srl t6,t4,0x5
    0x018e6023,  # 1d7198  subu t4,t4,t6
    0x24420001,  # 1d719c  addiu v0,v0,1
    0x10000006,  # 1d71a0  b 1d71bc <store>
    0x25a80001,  # 1d71a4  addiu t0,t5,1
    0x01a04825,  # 1d71a8  move t1,t5
    0x240e1000,  # 1d71ac  li t6,4096
    0x01cc7023,  # 1d71b0  subu t6,t6,t4
    0x000e7142,  # 1d71b4  srl t6,t6,0x5
    0x018e6021,  # 1d71b8  addu t4,t4,t6
    0xa56c0000,  # 1d71bc  sh t4,0(t3)
    0x01285826,  # 1d71c0  xor t3,t1,t0
    0x000b5e02,  # 1d71c4  srl t3,t3,0x18
    0x15600009,  # 1d71c8  bnez t3,1d71f0 <next>
    0x00000000,  # 1d71cc  nop
    0x908c0000,  # 1d71d0  lbu t4,0(a0)
    0x000a5200,  # 1d71d4  sll t2,t2,0x8
    0x00084200,  # 1d71d8  sll t0,t0,0x8
    0x00094a00,  # 1d71dc  sll t1,t1,0x8
    0x352900ff,  # 1d71e0  ori t1,t1,0xff
    0x014c5025,  # 1d71e4  or t2,t2,t4
    0x1000fff5,  # 1d71e8  b 1d71c0 <norm>
    0x24840001,  # 1d71ec  addiu a0,a0,1
    0x14e0ffdb,  # 1d71f0  bnez a3,1d7160 <bit>
    0x00000000,  # 1d71f4  nop
    0x03e00008,  # 1d71f8  jr ra
    0x00000000,  # 1d71fc  nop
)

BANNER = (
    # The centered announcement buffer expects full-width characters. The
    # caller provides two bytes with no terminator. Convert one isolated
    # token in stack scratch, then append as in the original function.
    0x27bdffb0,  # 30f2d8  addiu sp,sp,-80
    0x88820003,  # 30f2dc  lwl v0,3(a0)
    0x98820000,  # 30f2e0  lwr v0,0(a0)
    0x3042ffff,  # 30f2e4  andi v0,v0,0xffff
    0xafa20000,  # 30f2e8  sw v0,0(sp)
    0xffbf0048,  # 30f2ec  sd ra,72(sp)
    0x03a02025,  # 30f2f0  move a0,sp
    0x0c095a68,  # 30f2f4  jal 2569a0
    0x27a50008,  # 30f2f8  addiu a1,sp,8
    0x3c040091,  # 30f2fc  lui a0,0x91
    0x2484bfc8,  # 30f300  addiu a0,a0,-16440
    0x0c0abbdb,  # 30f304  jal 2aef6c
    0x27a50008,  # 30f308  addiu a1,sp,8
    0xdfbf0048,  # 30f30c  ld ra,72(sp)
    0x03e00008,  # 30f310  jr ra
    0x27bd0050,  # 30f314  addiu sp,sp,80
)


# In regular dialogue and single-column choices, names, locations and
# labels may arrive as Japanese full-width letters. Reverse WIDE at display
# time, leaving the original option buffers, banners, alternate typeface
# and save data intact. Script text need not start on an even address.
DIALOGUE = (
    0x90a80000,  # 1d78b8  lbu t0,0(a1)
    0x2d0b0083,  # 1d78bc  sltiu t3,t0,131
    0x1160000e,  # 1d78c0  beqz t3,1d78fc <case>
    0x90a90001,  # 1d78c4  lbu t1,1(a1)
    0x00094a00,  # 1d78c8  sll t1,t1,8
    0x01284825,  # 1d78cc  or t1,t1,t0
    0x3c0a001d,  # 1d78d0  lui t2,0x1d
    0x240b0020,  # 1d78d4  li t3,32
    0x2d68007b,  # 1d78d8  sltiu t0,t3,123
    0x1100fe92,  # 1d78dc  beqz t0,1d7328 <emit>
    0x95487800,  # 1d78e0  lhu t0,30720(t2)
    0x254a0002,  # 1d78e4  addiu t2,t2,2
    0x5509fffb,  # 1d78e8  bnel t0,t1,1d78d8 <next>
    0x256b0001,  # 1d78ec  addiu t3,t3,1
    0xa08b0000,  # 1d78f0  sb t3,0(a0)
    0x03e00008,  # 1d78f4  jr ra
    0x24820001,  # 1d78f8  addiu v0,a0,1
)


# The optional name can be the last word on the previous line. The
# printer has three 192-byte buffers. Lines 2 and 3 start with a two-byte
# indent. Look for the first NUL in the preceding line only. A full
# buffer with no terminator falls back to an uppercase initial.
PREVIOUS = (
    0x10000002,  # 1d72d0  b 1d72dc <scan>
    0x248aff3e,  # 1d72d4  addiu t2,a0,-194
    0x248aff40,  # 1d72d8  addiu t2,a0,-192
    0x91480000,  # 1d72dc  lbu t0,0(t2)
    0x11000197,  # 1d72e0  beqz t0,1d7940 <punctuation>
    0x254b0003,  # 1d72e4  addiu t3,t2,3
    0x1564fffc,  # 1d72e8  bne t3,a0,1d72dc <scan>
    0x254a0001,  # 1d72ec  addiu t2,t2,1
    0x10000198,  # 1d72f0  b 1d7954 <capital>
    0x24080001,  # 1d72f4  li t0,1
)


# A name and its comma disappear together when the name cannot be
# voiced. Check the visible punctuation. The printer keeps the address
# of the cursor in s1, 0xd80 bytes above the first line. Only the start
# of lines 2 and 3 needs the scan. The leaf routine emit preserves a0
# and a3, so a3 can hold the return address across the call.
CASE = (
    0x390a00df,  # 1d78fc  xori t2,t0,223
    0x1540fe89,  # 1d7900  bnez t2,1d7328 <emit>
    0x252bffff,  # 1d7904  addiu t3,t1,-1
    0x2d6a003a,  # 1d7908  sltiu t2,t3,58
    0x1140fe9c,  # 1d790c  beqz t2,1d7380 <pair>
    0x00801025,  # 1d7910  move v0,a0
    0x000b5840,  # 1d7914  sll t3,t3,1
    0x3c05001d,  # 1d7918  lui a1,0x1d
    0x00ab2821,  # 1d791c  addu a1,a1,t3
    0x03e03825,  # 1d7920  move a3,ra
    0x0c075cca,  # 1d7924  jal 1d7328 <emit>
    0x24a56f8c,  # 1d7928  addiu a1,a1,0x6f8c
    0x2629f342,  # 1d792c  addiu t1,s1,-3262
    0x1124fe67,  # 1d7930  beq t1,a0,1d72d0 <first>
    0x252900c0,  # 1d7934  addiu t1,t1,192
    0x1124fe67,  # 1d7938  beq t1,a0,1d72d8 <second>
    0x00805025,  # 1d793c  move t2,a0
    0x9148ffff,  # 1d7940  lbu t0,-1(t2)
    0x9149fffe,  # 1d7944  lbu t1,-2(t2)
    0x00094a00,  # 1d7948  sll t1,t1,8
    0x01094025,  # 1d794c  or t0,t0,t1
    0x39082c20,  # 1d7950  xori t0,t0,0x2c20
    0x2d080001,  # 1d7954  sltiu t0,t0,1
    0x00084140,  # 1d7958  sll t0,t0,5
    0x90890000,  # 1d795c  lbu t1,0(a0)
    0x312900df,  # 1d7960  andi t1,t1,0xdf
    0x01284825,  # 1d7964  or t1,t1,t0
    0x00e00008,  # 1d7968  jr a3
    0xa0890000,  # 1d796c  sb t1,0(a0)
)
