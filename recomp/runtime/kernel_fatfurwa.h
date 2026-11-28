// Fatal Fury: Wild Ambition: hand-written replacements for what N64Recomp can't translate
// (see tools/fatfurwa/fatfurwa.toml [patches] ignored, and docs/BOOT_PLAN_fatfurwa.md). Mirrors runtime/kernel.h of ReBuriki (MIT).
#ifndef FATFURWA_KERNEL_H
#define FATFURWA_KERNEL_H

#include "recomp.h"

#ifdef __cplusplus
extern "C" {
#endif

// Game code (addresses as loaded in RAM)
void func_800080B0(uint8_t* rdram, recomp_context* ctx); // the exception handler (never run: interrupts go to func_80008CA0)
void func_800083A0(uint8_t* rdram, recomp_context* ctx); // set the cache mode (Config)
void func_800083D4(uint8_t* rdram, recomp_context* ctx); // flush both caches + set the cache mode
void func_80008450(uint8_t* rdram, recomp_context* ctx); // flush the data cache
void func_80008494(uint8_t* rdram, recomp_context* ctx); // invalidate a cache range
void func_800084BC(uint8_t* rdram, recomp_context* ctx); // set the cache mode + flush the data cache
void func_800085A0(uint8_t* rdram, recomp_context* ctx); // the game's fatal-exception screen
void func_80009BF0(uint8_t* rdram, recomp_context* ctx); // write one TLB entry
void func_80009CC0(uint8_t* rdram, recomp_context* ctx); // random number (reads the cycle counter)

// BIOS service routines (BIOS 0x8000+, called through the RAM copy at 0x80004000, recompiled once at 0x9FC08000+)
void func_9FC08100(uint8_t* rdram, recomp_context* ctx); // write a TLB entry
void func_9FC09300(uint8_t* rdram, recomp_context* ctx); // map the 4 TLB pairs, framebuffer control bytes
void func_9FC09A3C(uint8_t* rdram, recomp_context* ctx); // link-board access (no link board here)
void func_9FC09B04(uint8_t* rdram, recomp_context* ctx); // set the cache mode
void func_9FC09B24(uint8_t* rdram, recomp_context* ctx); // flush the caches + set the cache mode
void func_9FC09C50(uint8_t* rdram, recomp_context* ctx); // text for the link-board debug port (nothing to do)

#ifdef __cplusplus
}
#endif

#endif
