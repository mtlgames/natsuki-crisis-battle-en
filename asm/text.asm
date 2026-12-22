; English text engines: copy tiles that tools/textgfx.py typeset, reveal them column by column.
; Record formats: tools/textgfx.py. Original routines: docs/re/text.md. build.py runs asar on the finished ROM.
hirom

!vram_tiles = $5010     ; VRAM word address of BG3 tile 2, the first of the battle text (kana tiles, no longer used)
!tile_bytes = 5*26*16
!map = $7E25D5          ; BG3 map buffer

; ---- 16x16 engine: cutscenes, VS card, EDIT labels ----

org $C25C3C             ; was: copy each character's glyph into the line buffer
    jml copy_tiles

org $C25D38             ; was: second 8 pixels of the character. One step now draws one 8-pixel column
    bra $0A
org $C25D48
    adc.w #$0002
org $C25D52
    adc.w #$0002
org $C25B9E             ; frames per step: 3 for 8 pixels (was 8 for 16). At 4, scene 16 (Rina's wink) ends before two full lines
    db $03

org $C2DB00             ; free space
copy_tiles:             ; M and X 16-bit; [$14] = record, [$00] = line buffer $7F:A000
    ldy.w #$0000
.code:
    lda [$14],y
    iny
    iny
    cmp.w #$FFFF
    bne .code
    lda [$14],y         ; tile bytes
    sta $06
    iny
    iny
    tya
    clc
    adc $14
    sta $10
    sep #$20
    lda $16
    sta $12
    rep #$20
    ldy.w #$0000
.word:
    lda [$10],y
    sta [$00],y
    iny
    iny
    cpy $06
    bcc .word
    jml $C25C5B
warnpc $C2DC00

; EDIT label: 12 columns instead of 10 (to the right edge of the screen). Entries 7 and 8 of the screen's map list
org $C32E17             ; map rows
    dw label_map, label_map+24
org $C32E29             ; their bytes
    dw 24, 24

org $C33A89             ; where the Japanese labels were (tools/insert.py wipes them)
label_map:
    dw $1100,$1101,$1102,$1103,$1104,$1105,$1106,$1107,$1108,$1109,$110A,$110B
    dw $1110,$1111,$1112,$1113,$1114,$1115,$1116,$1117,$1118,$1119,$111A,$111B
warnpc $C33B6D

; ---- 8x8 engine: battle speech boxes ----
; $15B6 state (bit 7 on: frames to wait), $15B7 0 = new string, 1 = typing line 1, 2 = line 2, $15B8 string, $15B9 column

org $C30F64             ; was: type the next character. M 8-bit, X 16-bit
    jmp type_column

org $C34B00             ; free space
type_column:
    lda.b #$C3
    sta $02
    rep #$20
    lda $15B8
    and.w #$00FF
    asl a
    tax
    lda.l $C319D5,x
    sta $00             ; [$00] = header: tail, end of line 1, start and end of line 2, tile address
    sep #$20
    lda $15B7
    beq .new
    dec a
    bne .line2

.line1:
    lda $15B9
    ldy.w #$0001
    cmp [$00],y
    bcs .next_line
    jsr column
    adc.w #$2002        ; attribute $20
    sta.l !map+$146,x   ; box row 1 = map row 5, column 3
    adc.w #26
    sta.l !map+$186,x
    adc.w #26
    sta.l !map+$1C6,x
    bra .wait

.next_line:
    inc $15B7
    ldy.w #$0002
    lda [$00],y
    sta $15B9
.line2:
    lda $15B9
    ldy.w #$0003
    cmp [$00],y
    bcs .end
    jsr column
    adc.w #$2002+(3*26) ; asar evaluates left to right
    sta.l !map+$186,x
    adc.w #26
    sta.l !map+$1C6,x
.wait:
    sep #$20
    inc $15B9
    lda.b #$84          ; 4 frames per column
    sta $15B6
    rts
.end:
    jmp $0FBF           ; the game's own end of string

.new:
    inc $15B7
    stz $15B9
    lda [$00]
    rep #$20
    bne .left
    lda.w #$20C7        ; tail under the right speaker
    sta.l $7E27F7
    lda.w #$20C8
    sta.l $7E2837
    bra .tiles
.left:
    lda.w #$60C7
    sta.l $7E27F1
    lda.w #$60C8
    sta.l $7E2831
.tiles:                 ; $C00E0A queues a DMA: $00 source, $03 size, $05 VRAM step, $06 VRAM address
    lda $00
    pha
    ldy.w #$0006
    lda [$00],y
    tax
    dey
    dey
    lda [$00],y
    stx $02
    sta $00
    lda.w #!tile_bytes
    sta $03
    lda.w #!vram_tiles
    sta $06
    sep #$20
    lda.b #$80
    sta $05
    jsl $C00E0A
    rep #$20
    pla
    sta $00
    sep #$20
    lda.b #$C3
    sta $02
    jmp .line1

column:                 ; A 8-bit = column -> A 16-bit = column, X = its map offset, carry clear
    rep #$20
    and.w #$00FF
    pha
    asl a
    tax
    pla
    clc
    rts
warnpc $C34C00
