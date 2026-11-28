#!/usr/bin/env python3
"""
Traduit le code de Fatal Fury: Wild Ambition en C avec N64Recomp, dans une copie (fork) de ReBuriki. Linux ou Windows.

    python3.11 translate_fatfurwa.py --fork ~/FatalFuryRecomp-repo --game fatfurwa.zip --n64recomp ~/N64Recomp

Ce que ca fait (memes etapes que tools/install/build_from_rom.py de ReBuriki, sans compiler le jeu):
  1. extract_fatfurwa.py -> <fork>/work/   (code, BIOS + listes de fonctions)
  2. installe sections_fatfurwa.py comme tools/sections.py (l'original est gardé en tools/sections_buriki.py),
     les listes dans tools/data/, et recomp/fatfurwa.toml
  3. make_symbols.py -> fatfurwa.syms.toml ; find_kernel_funcs.py (verifie que chaque fonction "noyau" est dans `ignored`)
  4. N64Recomp fatfurwa.toml -> recomp/generated/ ; fix_generated.py
Rien de ce qui est ecrit dans <fork>/work ou <fork>/recomp/generated ne doit etre publie (derive de ta ROM).
"""
import argparse
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.dirname(HERE)


def find(name):
    """Fichier du kit, que les fichiers soient ranges (tools/, recomp/) ou tous dans le meme dossier."""
    for d in (HERE, os.path.join(KIT, 'tools'), os.path.join(KIT, 'recomp'), KIT, os.getcwd()):
        p = os.path.join(d, name)
        if os.path.isfile(p):
            return p
    sys.exit(f"erreur: {name} introuvable (cherche a cote de ce script et dans {KIT}). Telecharge-le dans le meme dossier.")


def run(cmd, cwd, env, what):
    print('> ' + ' '.join(cmd), flush=True)
    p = subprocess.run(cmd, cwd=cwd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace')
    out = p.stdout or ''
    print(out.rstrip()[-3000:])
    if p.returncode != 0:
        sys.exit(f'erreur: {what} a echoue (code {p.returncode}).')
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--fork', required=True, help="dossier ReBuriki decompresse (ou ton fork)")
    ap.add_argument('--game', required=True, help='fatfurwa.zip')
    ap.add_argument('--n64recomp', required=True, help="dossier N64Recomp (avec build/N64Recomp)")
    a = ap.parse_args()
    a.game = os.path.abspath(os.path.expanduser(a.game))               # les sous-programmes tournent dans d'autres dossiers
    a.n64recomp = os.path.abspath(os.path.expanduser(a.n64recomp))
    fork, py = os.path.abspath(os.path.expanduser(a.fork)), sys.executable
    tools, rdir, work = (os.path.join(fork, 'tools'), os.path.join(fork, 'recomp'), os.path.join(fork, 'work'))
    exe = os.path.join(a.n64recomp, 'build', 'N64Recomp.exe' if os.name == 'nt' else 'N64Recomp')
    for p in (tools, rdir, exe):
        if not os.path.exists(p):
            sys.exit(f'erreur: {p} introuvable')
    os.makedirs(work, exist_ok=True)
    env = dict(os.environ, BURIKI_WORK=work, PYTHONPATH=tools)

    ex = find('extract_fatfurwa.py')
    find('analyze_hng64_game.py')
    bios = os.path.join(fork, 'roms', 'hng64', 'brom1.bin')
    if not os.path.exists(bios):
        sys.exit(f"erreur: {bios} introuvable (lance d'abord unpack_roms_fatfurwa.py)")
    run([py, ex, '--game', a.game, '--bios', bios, '--out', work], os.path.dirname(ex), env, "l'extraction")

    sec, bk = os.path.join(tools, 'sections.py'), os.path.join(tools, 'sections_buriki.py')
    if not os.path.exists(bk):
        shutil.copyfile(sec, bk)
    shutil.copyfile(find('sections_fatfurwa.py'), sec)
    os.makedirs(os.path.join(tools, 'data'), exist_ok=True)
    for part in ('text', 'bios'):
        shutil.copyfile(os.path.join(work, f'functions_{part}.txt'), os.path.join(tools, 'data', f'functions_{part}_fatfurwa.txt'))
    toml = open(find('fatfurwa.toml'), encoding='utf-8').read().replace('\\"kernel.h\\"', '\\"kernel_fatfurwa.h\\"')
    open(os.path.join(rdir, 'fatfurwa.toml'), 'w', encoding='utf-8', newline='\n').write(toml)

    run([py, os.path.join(tools, 'make_symbols.py'), 'fatfurwa.syms.toml'], rdir, env, 'make_symbols')
    run([py, os.path.join(tools, 'find_kernel_funcs.py'), 'fatfurwa.syms.toml', 'kernel_funcs.txt'], rdir, env,
        'find_kernel_funcs (une fonction noyau manque dans `ignored` de fatfurwa.toml)')
    gen = os.path.join(rdir, 'generated')
    shutil.rmtree(gen, ignore_errors=True)
    out = run([exe, 'fatfurwa.toml'], rdir, env, 'N64Recomp')
    if 'Error' in out:
        sys.exit('erreur: N64Recomp a signale une erreur (voir ci-dessus).')
    run([py, os.path.join(tools, 'fix_generated.py'), 'generated'], rdir, env, 'fix_generated')
    # (si N64Recomp signale des tables de sauts non reconnues, voir docs/BOOT_PLAN_fatfurwa.md)
    n = sum(1 for f in os.listdir(gen) if f.startswith('funcs_'))
    print(f'\nOK: {n} fichiers C dans {gen}')


if __name__ == '__main__':
    main()
