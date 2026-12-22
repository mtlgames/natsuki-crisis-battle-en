; Fight calls: load the fighter's name only, centre "NAME WINS", count the HYAKU wins in digits.
; Tiles, layouts and the !defines (names, verdict_x0-7, count_x1-3, digit): tools/letters.py. Original code: docs/re/graphics.md.
hirom

!queue_dma = $C00E0A    ; source $00, size $03, mode $05, VRAM word $06
!result_sprite = $C0E27F
!hyaku_sprite = $C0E2B6
!sprite = $0F77         ; layout number
!x = $0F7A
!y = $0F7C
!name_of = $C0DE5B      ; character -> name 0-7

; ---- result call ----

org $C0DFE3             ; was: load tiles 40-5F a second time, then work out who won
    jsl result_name
    nop #4
org $C0DDE4             ; was: x of WINS / LOSES / DRAW from a table by verdict
    jsl result_x
    nop #13

; ---- HYAKU lost: the same name and verdict ----

org $C0E151             ; was: load tiles 40-5F (not used here)
    jsl hyaku_name
org $C0E185             ; was: x of LOSES = B0
    jsl hyaku_x
    nop #5

; ---- HYAKU count: was 九 十 九 人抜き, 16 pixels each ----

org $C0E060             ; M 8-bit, X 16-bit; digits at $0F7F (units), $0F80 (tens), $0F81 (hundreds)
hyaku_count:
    ldx.w #$0042        ; was $60: above the fighters, like the result call (RESULT_Y in tools/letters.py)
    stx !y
    lda $0F81
    bne .hundred
    lda $0F80
    bne .ten
    ldx.w #!count_x1
    stx !x
    bra .units
.ten:
    ldx.w #!count_x2
    stx !x
    bra .tens
.hundred:
    ldx.w #!count_x3
    stx !x
    jsr .draw
.tens:
    lda $0F80
    jsr .draw
.units:
    lda $0F7F
    jsr .draw
    lda !x
    clc
    adc.b #6
    sta !x
    lda.b #11           ; BEATEN!!
    sta !sprite
    jsl !hyaku_sprite
    jmp $E123           ; the original goes on here
.draw:                  ; layouts 0-8 = digits 1-9, 9 = 0
    dec a
    bpl +
    lda.b #9
+   sta !sprite
    jsl !hyaku_sprite
    lda !x
    clc
    adc.b #!digit
    sta !x
    rts
    assert pc() <= $C0E123

org $C1FE00             ; free space
result_name:
    jsl $C0E426         ; who won: $0F7F = character (FF = draw), $0F80 = 0 wins, 1 loses, 2 draw
    lda $0F7F
    cmp.b #$FF
    bne load_name
    rtl
hyaku_name:
    lda $0912
load_name:              ; A = character: his 0x400 bytes of tiles to VRAM $7000
    phx
    jsr name_number
    txa
    asl #2
    clc
    adc.b #(!names>>8)&$FF
    sta $01
    lda.b #!names&$FF
    sta $00
    lda.b #!names>>16
    sta $02
    ldx.w #$0400
    stx $03
    lda.b #$80
    sta $05
    ldx.w #$7000
    stx $06
    jsl !queue_dma
    plx
    rtl

result_x:
    lda $0F7F
    cmp.b #$FF
    bne verdict_x
    ldx.w #$0080        ; a draw has no name
    stx !x
    rtl
hyaku_x:
    lda $0912
verdict_x:
    jsr name_number
    lda.l .table,x
    sta !x
    stz !x+1
    rtl
.table:
    db !verdict_x0,!verdict_x1,!verdict_x2,!verdict_x3,!verdict_x4,!verdict_x5,!verdict_x6,!verdict_x7

name_number:            ; A = character -> X = name 0-7
    pha
    lda.b #$00
    xba
    pla
    tax
    lda.l !name_of,x
    tax
    rts

hud_side:               ; M and X 16-bit; Y = 0 for 1P, $100 for 2P, X = the character's entry, $00 = his tiles
    cpy.w #$0100
    bcc .left
    inx                 ; 2P: his own VRAM address, and the copy of the name that ends at the right edge
    inx
    lda $00
    clc
    adc.w #!hud_right
    sta $00
.left:
    rtl
    assert pc() <= $C1FF00

; ---- names under the life bars ----

org $C0D285           ; was: CPY #$0100, BCC +2, INX, INX
    jsl hud_side
    nop #3
