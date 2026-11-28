// Tests for recomp/runtime/kernel_fatfurwa.cpp against a small fake hardware layer.
// Build (ReBuriki unpacked in $RB):
//   g++ -std=c++17 -Wall -I tests/mock -I $RB/recomp/runtime -I recomp/runtime \
//       tests/test_kernel_fatfurwa.cpp recomp/runtime/kernel_fatfurwa.cpp -o /tmp/test_kernel_fatfurwa && /tmp/test_kernel_fatfurwa
#include <cstdio>
#include <cstdlib>
#include <cstdarg>
#include <cstring>
#include <vector>
#include "hw.h"
#include "kernel_fatfurwa.h"

// ---- fake hardware ----
uint8_t* g_ram;
uint32_t g_cop0_status = 0;
uint64_t g_ticks, g_next_event; const char* g_func_ring[HW_FUNC_RING]; uint32_t g_func_ring_pos;
void hw_events(uint8_t*, recomp_context*) {}
void (*g_fatal_hook)(const char*) = nullptr;
static uint32_t fake_level = 0;
static std::vector<uint32_t> ack_writes;
struct Tlb { uint32_t index, mask, hi, p0, p1; };
static std::vector<Tlb> tlb_writes;
extern "C" {
uint32_t hw_read32(uint32_t a) { return a == 0xBF701104u ? fake_level : 0xDEAD0000u; }
uint16_t hw_read16(uint32_t) { return 0; }
uint8_t  hw_read8(uint32_t) { return 0; }
void hw_write32(uint32_t a, uint32_t v) { if (a == 0xBF70111Cu) ack_writes.push_back(v); else { printf("unexpected hw write %08X\n", a); exit(1); } }
void hw_write16(uint32_t, uint16_t) {}
void hw_write8(uint32_t, uint8_t) {}
void hw_tlb_write(uint32_t i, uint32_t m, uint32_t h, uint32_t p0, uint32_t p1) { tlb_writes.push_back({i, m, h, p0, p1}); }
[[noreturn]] void hw_fatal(const char* fmt, ...) { va_list ap; va_start(ap, fmt); printf("FATAL: "); vprintf(fmt, ap); printf("\n"); va_end(ap); exit(2); }
}

static int fails = 0;
#define CHECK(c) do { if (!(c)) { printf("  FAIL line %d: %s\n", __LINE__, #c); fails++; } } while (0)
static uint32_t ramw(uint32_t a) { return *(uint32_t*)(g_ram + (a & 0x1FFFFFFF)); }
static void setw(uint32_t a, uint32_t v) { *(uint32_t*)(g_ram + (a & 0x1FFFFFFF)) = v; }
static uint8_t ramb(uint32_t a) { return g_ram[(a & 0x1FFFFFFF) ^ 3]; }
static void setb(uint32_t a, uint8_t v) { g_ram[(a & 0x1FFFFFFF) ^ 3] = v; }

uint32_t g_count_value = 0x12345678;
extern "C" uint32_t hw_cop0_count(void) { return g_count_value; }
extern "C" recomp_func_t* get_function(int32_t v) { hw_fatal("unknown function %08X", (uint32_t)v); }

int main() {
    g_ram = (uint8_t*)calloc(1, HW_RAM_SIZE);
    recomp_context ctx = {};
    ctx.r29 = (gpr)(int32_t)0x80003F00u;

    printf("TLB write (func_80009BF0):\n");
    setw(0x80003F00u + 0x10, 0x30000000u);                 // [sp+0x10]: odd page
    ctx.r4 = 5; ctx.r5 = 0x01FFE000; ctx.r6 = (gpr)(int32_t)0xC0001234u; ctx.r7 = 0x20000000;
    func_80009BF0(g_ram, &ctx);
    CHECK(tlb_writes.size() == 1);
    CHECK(tlb_writes[0].index == 5 && tlb_writes[0].mask == 0x01FFE000 && tlb_writes[0].hi == 0xC0000000u);
    CHECK(tlb_writes[0].p0 == 0x20000000u && tlb_writes[0].p1 == 0x30000000u);

    printf("random number (func_80009CC0):\n");
    ctx.r28 = (gpr)(int32_t)0x800915D0u;                    // gp
    for (int i = 0; i < 256; i++) setb(0x800768A0u + i, (uint8_t)(i * 7 + 3));
    setw(0x800915D0u - 0x778C, 0x00005A00u);                // lhu at gp-0x778C (halfword at +2 of the word, big endian)
    ctx.r2 = ctx.r3 = 0;
    func_80009CC0(g_ram, &ctx);
    CHECK((uint32_t)ramw(0x800915D0u - 0x7790) == g_count_value);          // Count stored at gp-0x7790
    CHECK((uint32_t)ctx.r11 == g_count_value);                              // t3
    CHECK(ctx.r2 == (ctx.r2 & 0xFF));                                       // result is a byte

    printf("BIOS TLB write (func_9FC08100):\n");
    tlb_writes.clear();
    ctx.r4 = (gpr)(int32_t)0xC0000000u; ctx.r5 = 0x20000000; ctx.r6 = 1; ctx.r7 = 0x01FFE000;
    func_9FC08100(g_ram, &ctx);
    CHECK(tlb_writes.size() == 1 && tlb_writes[0].index == 1 && tlb_writes[0].p0 == 0x20000000u && tlb_writes[0].p1 == 0x21000000u);

    printf("cache functions and BIOS stubs change nothing visible:\n");
    gpr r8 = ctx.r8, r29 = ctx.r29;
    func_800083A0(g_ram, &ctx); func_800083D4(g_ram, &ctx); func_80008450(g_ram, &ctx);
    func_80008494(g_ram, &ctx); func_800084BC(g_ram, &ctx); func_9FC09B04(g_ram, &ctx); func_9FC09B24(g_ram, &ctx);
    func_9FC09C50(g_ram, &ctx);
    CHECK(ctx.r8 == r8 && ctx.r29 == r29);
    ctx.r2 = 99; func_9FC09A3C(g_ram, &ctx);
    CHECK(ctx.r2 == 0);                                                    // no link board

    printf(fails ? "\n%d check(s) FAILED\n" : "\nall checks passed\n", fails);
    return fails ? 1 : 0;
}
