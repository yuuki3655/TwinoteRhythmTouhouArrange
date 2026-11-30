; SPDX-License-Identifier: Apache-2.0 (the scene only, not the music: LICENSE.md)
;
; Scene for UNOwen (unowen.py, 155 BPM, 226 beats). The art is our own
; (scenes/unowen/make_art.py): a mountain shrine at night.
;
; A custom scene (the engine's docs/custom-scenes.md): its own box,
; sprites, palettes and animation code, all in this song's bank.
; songc INCLUDEs this file inside the song's section and puts UNOwen_Scene
; and UNOwen_SceneDef in the header. 1 beat = 23 frames.
;
; A night at a mountain shrine: a torii between two cedars, stone steps. The
; moon crosses the sky; fireworks go up behind the shrine and burst on the beat.
; The sky and the light (the torii's plaque) change color by section:
;   beats   0-40   A        dark plum sky, lantern glow; a firework on every bar
;                           line of the 5/4 riff
;   beats  40-72   B        lantern red; one every 4 beats
;   beats  72-136  theme    scarlet sky, golden light; two at the start of each
;                           statement, one every 4 beats, then every 2
;   beats 136-168  B        lantern red; one every 4 beats
;   beats 168-170  break    the silent bar: the sky goes black and empty
;   beats 170-202  theme    scarlet and gold again; one every 2 beats
;   beats 202-222  A        dark plum; one on every bar line
;   beats 222-226  end      three at once in the first light: dawn violet, the
;                           moon gone
;
; Scene tiles: 0-17 box, 18-21 moon, 22 rocket, 23-35 bursts.
; OAM slots: 0-26 three fireworks (9 each), 27-30 moon.
; Labels are file-local; every DEF and macro here starts with UO_ / uo_.

INCLUDE "src/scene/scene.inc"
INCLUDE "{SONG_GFX_DIR}/gfx.inc"

; A firework rises for UO_RISE frames (1 beat), then bursts; frames since the
; burst at which its pictures change:
DEF UO_RISE   EQU 23
DEF UO_T1     EQU 4                     ; flash, then the small burst
DEF UO_T2     EQU 11                    ; the full ring
DEF UO_T3     EQU 22                    ; sparks, sinking
DEF UO_TWINK  EQU 30                    ; sparks, twinkling
DEF UO_TEND   EQU 38                    ; gone
DEF UO_SHOTS  EQU 3                     ; fireworks at once
DEF UO_SLOTS  EQU 9                     ; sprites of one firework
DEF UO_PLACES EQU 9                     ; entries of UO_Places

; scene tiles
DEF UO_T_MOON EQU 18
DEF UO_T_ROCKET EQU 22
DEF UO_T_BURST  EQU 23                  ; 1 + 3 x 4 tiles
ASSERT SCENEGFX_BOX_TILES <= UO_T_MOON, "the box has too many tiles"

; tiles of scenes/unowen/sprites.png (see make_art.py)
DEF UO_SH_MOON    EQU 0
DEF UO_SH_FIRE    EQU 4                 ; 14 tiles: the rocket, the bursts

; OAM slots
DEF UO_S_SHOT EQU 0
DEF UO_S_MOON EQU UO_SHOTS * UO_SLOTS
DEF UO_XFLIP  EQU $20                   ; OAM attributes
DEF UO_YFLIP  EQU $40

; screen positions (the box is at x 88, y 16)
DEF UO_MOON_X0 EQU 88 + 2               ; + 3/16 px a beat (42 px by the end)
DEF UO_MOON_Y  EQU 16 + 2
DEF UO_GROUND EQU 16 + 34              ; a rocket lower than this is behind the steps

; wSceneUser
RSSET 0
DEF UO_FLAGS RB 1                       ; UOF_*
DEF UO_SHOT  RB 1                       ; the firework to launch next (0-2)
DEF UO_PLACE RB 1                       ; its entry of UO_Places
DEF UO_SLOT  RB 1                       ; first OAM slot of the firework being drawn
DEF UO_PAL   RB 1                       ; its OBJ palette
DEF UO_FIRES RB 0                       ; UO_SHOTS fireworks:
; one firework
DEF F_AGE EQU 0                         ; frames since its launch + 1, 0 = none
DEF F_X   EQU 1                         ; the burst's top left (screen)
DEF F_Y   EQU 2
DEF F_PAL EQU 3                         ; OBJ palette
DEF F_SIZE EQU 4
RSSET _RS + UO_SHOTS * F_SIZE
ASSERT _RS <= SCENE_USER_SIZE
DEF UOF_NOMOON EQU 1

DEF RGB_UO_PLUM    EQU $3008            ; A: dark plum
DEF RGB_UO_GLOW    EQU $25BF            ; lantern glow
DEF RGB_UO_LANTERN EQU $0C5A            ; B: lantern red
DEF RGB_UO_FLAME   EQU $1EDF
DEF RGB_UO_SCARLET EQU $084F            ; theme: scarlet sky
DEF RGB_UO_GOLD    EQU $239F
DEF RGB_UO_BLACK   EQU $0000            ; the silent bar
DEF RGB_UO_DIM     EQU $2108
DEF RGB_UO_DAWN    EQU $5D0E            ; end: dawn violet
DEF RGB_UO_FIRST   EQU $477F

UNOwen_SceneDef:
    scene_def_show   0                  ; no default components
    scene_def_tiles  UO_BoxTiles, 0, SCENEGFX_BOX_TILES
    scene_def_tiles  UO_SpriteTiles + UO_SH_MOON * 16, UO_T_MOON, 4
    scene_def_tiles  UO_SpriteTiles + UO_SH_FIRE * 16, UO_T_ROCKET, 14
    scene_def_box    UO_BoxMap, UO_BoxAttr
    scene_def_bgpal  UO_BoxPal
    scene_def_objpal UO_SpritePal, 0, SCENEGFX_SPRITES_PALS
    scene_def_update UO_Update
    scene_def_end

; --- Script ----------------------------------------------------------------------

; In scene_asm code: set the sky to RGB555 \1 and the light to RGB555 \2.
MACRO uo_colors
    ld a, SCENE_COL_SKY
    ld de, \1
    call SceneSetBGColor
    ld a, SCENE_COL_LIGHT
    ld de, \2
    call SceneSetBGColor
ENDM

; One firework (or \2) bursting on beat \1: launched a beat earlier.
MACRO uo_burst
    scene_wait_beat (\1) - 1
    IF _NARG > 1
        REPT \2
            scene_call UO_Launch
        ENDR
    ELSE
        scene_call UO_Launch
    ENDC
ENDM

; A firework bursting on beats \1, \1 + \3 ... up to \2.
MACRO uo_bursts
    FOR UO_BEAT, \1, (\2) + 1, \3
        uo_burst UO_BEAT
    ENDR
ENDM

UNOwen_Scene:
    scene_default                       ; the definition's colors, no components
    scene_asm
        uo_colors RGB_UO_PLUM, RGB_UO_GLOW
        scene_resume
    uo_bursts 5, 35, 5                  ; the bar lines

; --- B: off-beat stabs ----------------------------------------------------------
    uo_burst 40
    scene_wait_beat 40
    scene_asm
        uo_colors RGB_UO_LANTERN, RGB_UO_FLAME
        scene_resume
    uo_bursts 44, 68, 4

; --- theme ----------------------------------------------------------------------
    uo_burst 72, 2
    scene_wait_beat 72
    scene_asm
        uo_colors RGB_UO_SCARLET, RGB_UO_GOLD
        scene_resume
    uo_bursts 76, 100, 4
    uo_burst 102                        ; the long Bb
    uo_burst 104, 2                     ; the second statement
    uo_bursts 106, 134, 2

; --- B --------------------------------------------------------------------------
    uo_burst 136
    scene_wait_beat 136
    scene_asm
        uo_colors RGB_UO_LANTERN, RGB_UO_FLAME
        scene_resume
    uo_bursts 140, 164, 4               ; the last one is gone by the silent bar

; --- the silent bar -------------------------------------------------------------
    scene_wait_beat 168
    scene_asm
        uo_colors RGB_UO_BLACK, RGB_UO_DIM
        scene_resume

; --- theme ----------------------------------------------------------------------
    uo_burst 170, 2
    scene_wait_beat 170
    scene_asm
        uo_colors RGB_UO_SCARLET, RGB_UO_GOLD
        scene_resume
    uo_bursts 172, 200, 2

; --- A: the riff again ----------------------------------------------------------
    uo_burst 202
    scene_wait_beat 202
    scene_asm
        uo_colors RGB_UO_PLUM, RGB_UO_GLOW
        scene_resume
    uo_bursts 207, 217, 5

; --- end: the first light -------------------------------------------------------
    uo_burst 222, 3
    scene_wait_beat 222
    scene_asm
        uo_colors RGB_UO_DAWN, RGB_UO_FIRST
        scene_resume
    scene_set UO_FLAGS, UOF_NOMOON
    scene_end

; Launch the next firework, at the next place.
UO_Launch:
    ld a, [wSceneUser + UO_PLACE]
    ld b, a
    inc a
    cp UO_PLACES
    jr c, .place
    xor a
.place
    ld [wSceneUser + UO_PLACE], a
    ld a, b                             ; de = UO_Places + 3 * place
    add a
    add b
    add LOW(UO_Places)
    ld e, a
    adc HIGH(UO_Places)
    sub e
    ld d, a
    ld a, [wSceneUser + UO_SHOT]
    ld b, a
    inc a
    cp UO_SHOTS
    jr c, .shot
    xor a
.shot
    ld [wSceneUser + UO_SHOT], a
    ld a, b                             ; hl = the firework
    add a
    add a
    add LOW(wSceneUser + UO_FIRES)
    ld l, a
    adc HIGH(wSceneUser + UO_FIRES)
    sub l
    ld h, a
    ld a, 1
    ld [hli], a                         ; F_AGE
    ld b, 3                             ; F_X, F_Y, F_PAL
.copy
    ld a, [de]
    inc de
    ld [hli], a
    dec b
    jr nz, .copy
    ret

; Where fireworks burst (top left of the 24 x 24 burst; sinking sparks stay
; inside the picture) and their OBJ palettes.
UO_Places:
    db 88 + 23, 16 +  4, 2              ; left, right, center in turn: fireworks
    db 88 +  5, 16 +  9, 3              ; bursting together stay apart
    db 88 + 41, 16 +  6, 0
    db 88 + 22, 16 + 12, 4
    db 88 +  6, 16 +  5, 2
    db 88 + 40, 16 + 11, 5
    db 88 + 24, 16 +  7, 0
    db 88 +  5, 16 + 13, 4
    db 88 + 41, 16 +  4, 3
ASSERT @ - UO_Places == UO_PLACES * 3

; --- Hook ------------------------------------------------------------------------

; Every update: the fireworks' ages when the clock runs, then the sprites.
UO_Update:
    ld a, [wSceneFrame + 1]             ; $FFFF: the clock has not started
    inc a
    jr z, .draw
    ld a, [wSceneDelta]                 ; fireworks run on the song clock
    ld c, a
    ld hl, wSceneUser + UO_FIRES
    ld de, F_SIZE
    ld b, UO_SHOTS
.age
    ld a, [hl]
    and a
    jr z, .aged
    add c
    jr c, .gone
    cp 1 + UO_RISE + UO_TEND
    jr c, .store
.gone
    xor a
.store
    ld [hl], a
.aged
    add hl, de
    dec b
    jr nz, .age

.draw
    ld hl, wSceneUser + UO_FIRES
    xor a
.fire
    ld [wSceneUser + UO_SLOT], a
    push hl
    call UO_DrawFire
    pop hl
    ld de, F_SIZE
    add hl, de
    ld a, [wSceneUser + UO_SLOT]
    add UO_SLOTS
    cp UO_SHOTS * UO_SLOTS
    jr nz, .fire

    ld a, [wSceneUser + UO_FLAGS]       ; the moon: 3/16 px right a beat
    and UOF_NOMOON
    jr nz, .hideMoon
    ld a, [wScenePhase + 3]
    cp $F8                              ; the lead-in: negative beats
    jr c, .moonBeat
    xor a
.moonBeat
    srl a                               ; beat / 4 * 3 / 4 (beats 0-225)
    srl a
    ld b, a
    add a
    add b
    srl a
    srl a
    add UO_MOON_X0
    ld c, a
    ld b, UO_MOON_Y
    ld hl, UO_MoonMeta
    ld a, UO_S_MOON
    jp SceneDrawMetasprite
.hideMoon
    ld a, UO_S_MOON
    ld b, 4
    jp SceneHideSlots

; Draw the firework hl in its slots (UO_SLOT on) and hide the ones left over.
UO_DrawFire:
    ld a, [hli]                         ; F_AGE
    and a
    jr z, .none
    dec a
    ld d, a
    ld a, [hli]
    ld c, a                             ; c = x
    ld a, [hli]
    ld b, a                             ; b = y
    ld a, [hl]
    ld [wSceneUser + UO_PAL], a
    ld a, d
    sub UO_RISE
    jr nc, .burst
    cpl                                 ; rising, 1 1/2 px a frame
    inc a                               ; frames to the burst
    ld d, a
    srl a
    add d
    add b
    ld b, a
    cp UO_GROUND
    jr nc, .none
    ld hl, UO_RocketMeta
    jr .draw
.burst
    ld hl, UO_Burst0Meta
    cp UO_T1
    jr c, .draw
    ld hl, UO_Burst1Meta
    cp UO_T2
    jr c, .draw
    ld hl, UO_Burst2Meta
    cp UO_T3
    jr c, .draw
    ld d, a
    cp UO_TWINK
    jr c, .sparks
    bit 1, a                            ; twinkling: 2 frames on, 2 off
    jr z, .none
.sparks
    ld a, d                             ; sinking, 1 px every 4 frames
    sub UO_T3
    srl a
    srl a
    add b
    ld b, a
    ld hl, UO_Burst3Meta
.draw
    ld a, [wSceneUser + UO_SLOT]
    call SceneDrawMetasprite
    ld c, a                             ; c = the next slot
    ld a, [wSceneUser + UO_SLOT]        ; its color: the palette in the attributes
    ld b, a
    add a
    add a
    add LOW(wShadowOAM) + 3
    ld l, a
    ld h, HIGH(wShadowOAM)
    ld de, 4
    ld a, [wSceneUser + UO_PAL]
.color
    push af
    or [hl]
    ld [hl], a
    pop af
    add hl, de
    inc b
    ld d, a
    ld a, b
    cp c
    ld a, d
    ld d, 0
    jr nz, .color
    ld a, [wSceneUser + UO_SLOT]        ; hide the rest
    add UO_SLOTS
    sub c
    ret z
    ld b, a
    ld a, c
    jp SceneHideSlots
.none
    ld a, [wSceneUser + UO_SLOT]
    ld b, UO_SLOTS
    jp SceneHideSlots

UO_MoonMeta:
    db 4
    db 0, 0, UO_T_MOON + 0, 1
    db 0, 8, UO_T_MOON + 1, 1
    db 8, 0, UO_T_MOON + 2, 1
    db 8, 8, UO_T_MOON + 3, 1
; The fireworks. A burst is 24 x 24: four tiles (corner, top edge, left edge,
; center), mirrored. The palette is added when it is drawn.
UO_RocketMeta:
    db 1
    db 8, 8, UO_T_ROCKET, 0
UO_Burst0Meta:
    db 1
    db 8, 8, UO_T_BURST, 0
MACRO uo_burst_meta                     ; \1 = first tile
    db 9
    db  0,  0, (\1) + 0, 0
    db  0,  8, (\1) + 1, 0
    db  0, 16, (\1) + 0, UO_XFLIP
    db  8,  0, (\1) + 2, 0
    db  8,  8, (\1) + 3, 0
    db  8, 16, (\1) + 2, UO_XFLIP
    db 16,  0, (\1) + 0, UO_YFLIP
    db 16,  8, (\1) + 1, UO_YFLIP
    db 16, 16, (\1) + 0, UO_XFLIP | UO_YFLIP
ENDM
UO_Burst1Meta:
    uo_burst_meta UO_T_BURST + 1
UO_Burst2Meta:
    uo_burst_meta UO_T_BURST + 5
UO_Burst3Meta:
    uo_burst_meta UO_T_BURST + 9

; --- Art (scenes/unowen/*.png, converted by tools/scenegfx.py) --------------------
UO_BoxMap:    INCBIN "{SONG_GFX_DIR}/box.map"
UO_BoxAttr:   INCBIN "{SONG_GFX_DIR}/box.attr"
UO_BoxPal:    INCBIN "{SONG_GFX_DIR}/box.pal"
UO_SpritePal: INCBIN "{SONG_GFX_DIR}/sprites.pal"
    scene_align_tiles
UO_BoxTiles:    INCBIN "{SONG_GFX_DIR}/box.2bpp"
    scene_align_tiles
UO_SpriteTiles: INCBIN "{SONG_GFX_DIR}/sprites.2bpp"
