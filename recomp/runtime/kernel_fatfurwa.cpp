// Fatal Fury: Wild Ambition: hand-written versions of the functions that use CPU control instructions, and of the BIOS
// service routines the game calls. Each one mirrors the original MIPS code, quoted in the comments (read from the ROM's
// own listing; see docs/BOOT_PLAN_fatfurwa.md). Style and helpers follow ReBuriki's kernel.cpp (MIT).
// The interrupt path needs nothing here: the game's own dispatcher func_80008CA0 is ordinary code (see hw_events).
#include <cstdio>
#include "kernel_fatfurwa.h"
#include "hw.h"

extern "C" {

// 800080B0: the exception handler. It is copied to 0x80000180 by the startup code, saves the registers, reads
// Cause/EPC and, for an interrupt (code 0), calls func_80008CA0. The recomp delivers interrupts itself (hw_events).
void func_800080B0(uint8_t* rdram, recomp_context* ctx) {
    (void)rdram; (void)ctx;
    hw_fatal("the exception handler func_800080B0 was called directly (interrupts go to func_80008CA0)");
}

// 800085A0: the game's fatal-exception screen: saves every register, reads Cause/Status/EPC, prints a dump.
void func_800085A0(uint8_t* rdram, recomp_context* ctx) {
    (void)rdram;
    hw_fatal("the game called its crash screen (func_800085A0). ra=%08X sp=%08X", (uint32_t)ctx->r31, (uint32_t)ctx->r29);
}

// 80009BF0: write one TLB entry.
//   a0 = index, a1 = page mask, a2 = virtual address (EntryHi, low 13 bits cleared),
//   a3 = physical address of the even page, [sp+0x10] = physical address of the odd page.
//   EntryLo = ((physical >> 6) & 0x07FFFFC0) + 0x17 ; tlbwi
void func_80009BF0(uint8_t* rdram, recomp_context* ctx) {
    (void)rdram;
    const uint32_t phys1 = (uint32_t)MEM_W(0x10, ctx->r29);
    hw_tlb_write((uint32_t)ctx->r4, (uint32_t)ctx->r5, (uint32_t)ctx->r6 & 0xFFFFE000u, (uint32_t)ctx->r7, phys1);
}

// 80009CC0: random number generator.
//   mfc0 t3,Count ; sw t3,-0x7790(gp) ; lhu v0,-0x778C(gp) ; lw v1,-0x7790(gp)
//   v1 = (v0 + v1) & 0xFF ; v1 = lbu 0x800768A0[v1] ; v0 ^= v1 ; sh v0,-0x778C(gp) ; return v0 & 0xFF
void func_80009CC0(uint8_t* rdram, recomp_context* ctx) {
    (void)rdram;
    const uint32_t count = hw_cop0_count();
    ctx->r11 = (gpr)(int32_t)count;
    MEM_W(-0x7790, ctx->r28) = count;
    ctx->r2 = MEM_HU(-0x778C, ctx->r28);
    ctx->r3 = MEM_W(-0x7790, ctx->r28);
    ctx->r3 = (gpr)(int32_t)((uint32_t)(ctx->r2 + ctx->r3) & 0xFF);
    ctx->r1 = (gpr)(int32_t)(0x80070000u + (uint32_t)ctx->r3);
    ctx->r3 = MEM_BU(0x68A0, ctx->r1);
    ctx->r2 = ctx->r2 ^ ctx->r3;
    MEM_H(-0x778C, ctx->r28) = (uint16_t)ctx->r2;
    ctx->r2 = ctx->r2 & 0xFF;
}

// ---- cache routines of the game: there are no caches in the recomp ----
// 800083A0: Config = (Config & ~0x3F) | 0x23 (saves and restores at).
void func_800083A0(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }
// 800083D4: invalidate the instruction cache (0x80000000-0x80004000), Config |= 0x22, write back the data cache
// (0x80000000-0x80002000). Saves and restores t0-t2.
void func_800083D4(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }
// 80008450: write back the data cache over 0x80000000-0x80002000. Saves and restores t0-t2.
void func_80008450(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }
// 80008494: invalidate the instruction cache over 0x80300000-0x80304000 (32-byte steps). Uses t0-t2.
void func_80008494(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }
// 800084BC: Config |= 0x22, write back the data cache over 0x80380000-0x80382000. Uses t0-t2.
void func_800084BC(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }

// ---- BIOS service routines (BIOS 0x8000+, called through the RAM copy at 0x80004000) ----

// 9FC08100: write a TLB entry. a0 = virtual address (EntryHi), a1 = physical address of the
// even page (odd page = a1 + 16 MB), a2 = index, a3 = page mask.
//   EntryLo0 = (a1 >> 6) | 0x17 ; EntryLo1 = EntryLo0 + 0x40000
void func_9FC08100(uint8_t* rdram, recomp_context* ctx) {
    (void)rdram;
    uint32_t phys0 = (uint32_t)ctx->r5 & ~0xFFFu;
    ctx->r8 = (gpr)(int32_t)(uint32_t)ctx->r4;      // leaves t0 = a0, as the original does
    ctx->r10 = 0x40000;                              // t2
    hw_tlb_write((uint32_t)ctx->r6, (uint32_t)ctx->r7, (uint32_t)ctx->r4, phys0, phys0 + 0x01000000u);
}

// 9FC09300: turn caches on (Config, no-op here), map 4 TLB pairs, then write the
// framebuffer control bytes at 0xD0000000 = 01, [2] = 00, [3] = 02. Returns via t1 = ra.
void func_9FC09300(uint8_t* rdram, recomp_context* ctx) {
    gpr ra = ctx->r31;
    ctx->r9 = ra;                                    // t1
    ctx->r23 = 8;                                    // s7
    struct { uint32_t va, pa, index; } maps[] = {
        {0xC0000000u, 0x20000000u, 0}, {0xD0000000u, 0x30000000u, 1},
        {0xE0000000u, 0x60000000u, 4}, {0x60000000u, 0xC0000000u, 7},
    };
    for (auto& m : maps) {
        ctx->r4 = (gpr)(int32_t)m.va; ctx->r5 = (gpr)(int32_t)m.pa;
        ctx->r6 = m.index;            ctx->r7 = 0x01FFE000;
        func_9FC08100(rdram, ctx);
    }
    ctx->r12 = 2; ctx->r10 = (gpr)(int32_t)0xD0000000u; ctx->r11 = 1;
    MEM_B(0, ctx->r10) = 1;
    MEM_B(2, ctx->r10) = 0;
    MEM_B(3, ctx->r10) = 2;
    ctx->r31 = ra;
}

// 9FC09A3C: access to the link board (the arcade's network option), through its dual-port memory at 0xC0001000:
//   ra' = ra ; [0xC0001001] = 0 ; call the BIOS routine at table offset a1 ; return v0 = [0xC0001001]
// Without a link board that byte stays 0, which is what the game is shown here.
void func_9FC09A3C(uint8_t* rdram, recomp_context* ctx) {
    (void)rdram;
    ctx->r2 = 0;
}

// 9FC09B04: set the cache mode in Config. Caches don't exist in the recomp: nothing to do.
void func_9FC09B04(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }

// 9FC09B24: invalidate/write back both caches, set the cache mode. Nothing to do.
void func_9FC09B24(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }

// 9FC09C50: writes a record (a1..a3) into the link board's debug queue at 0xC0001000. Nothing to do here.
void func_9FC09C50(uint8_t* rdram, recomp_context* ctx) { (void)rdram; (void)ctx; }

} // extern "C"
