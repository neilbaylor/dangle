#!/usr/bin/env python3
# make_three.py OUT.js : three.js r160 with only the parts Dangle names (as THREE.<name> or T.<name>), bundled from the release's own source (after Tee Party's tools/three/make_three.py).
# Shader texts are taken from the release file itself, so every text the game patches is the same. parts.json lists what is in; the build should stop if the game names a part that is not.
import sys, os, re, glob, json, subprocess, shutil
OUT = sys.argv[1]; H = os.path.dirname(os.path.abspath(__file__)); PK = '/home/claude/hockey/node_modules/three'; EB = '/opt/npm-tools/node_modules/esbuild/bin/esbuild'
SRC = sys.argv[2:] or glob.glob('/home/claude/engine/o_base/*.js') + glob.glob('/home/claude/engine/o_base/*/*.js') + ['/home/claude/engine/o_base/index.html']
rel = PK + '/build/three.cjs'
allx = set(json.loads(subprocess.run(['node', '-e', 'console.log(JSON.stringify(Object.keys(require(process.argv[1]))))', rel], capture_output=True, text=True, check=True).stdout))
used = set()
for f in SRC:
    if f.endswith('three.min.js'): continue
    s = open(f, encoding='utf-8', errors='ignore').read()
    used |= set(re.findall(r'\b(?:THREE|T)\.([A-Za-z_][A-Za-z0-9_]*)', s))
    assert not re.search(r'\bTHREE\s*\[', s), ('THREE[...] in', f)
parts = sorted(used & allx)
w = H + '/_cut'; shutil.rmtree(w) if os.path.isdir(w) else None; shutil.copytree(PK + '/src', w)
chunk = json.loads(subprocess.run(['node', '-e', 'const T=require(process.argv[1]),m=new T.ShaderMaterial();console.log(JSON.stringify(Object.assign({default_vertex:m.vertexShader,default_fragment:m.fragmentShader},T.ShaderChunk)))', rel], capture_output=True, text=True, check=True).stdout)
n = 0
for f in glob.glob(w + '/**/*.glsl.js', recursive=True):
    s = open(f, encoding='utf-8').read(); k = os.path.basename(f)[:-8]
    if k in chunk and s.count('/* glsl */`') == 1: s = re.sub(r'/\* glsl \*/`[^`]*`', lambda m: json.dumps(chunk[k]), s); n += 1; open(f, 'w', encoding='utf-8').write(s)
    elif k + '_vert' in chunk and s.count('/* glsl */`') == 2:
        for q, kk in (('vertex', k + '_vert'), ('fragment', k + '_frag')): s, c = re.subn(r'(export const ' + q + r' = )/\* glsl \*/`[^`]*`', lambda m: m[1] + json.dumps(chunk[kk]), s); assert c == 1, (f, q)
        n += 2; open(f, 'w', encoding='utf-8').write(s)
    elif k not in ('vsm',): raise SystemExit('shader file not understood: ' + f)  # (vsm: its own two texts, not in ShaderChunk and not used: left as the source has them)
e = w + '/_entry.js'; open(e, 'w').write('import { ' + ', '.join(parts) + " } from './Three.js';\nglobalThis.THREE = { " + ', '.join(parts) + ' };\n')
r = subprocess.run([EB, e, '--bundle', '--minify', '--format=iife', '--target=es2020', '--legal-comments=none'], capture_output=True); assert not r.returncode, r.stderr.decode()[-900:]
js = b'/**\n * @license\n * Copyright 2010-2023 Three.js Authors\n * SPDX-License-Identifier: MIT\n * (r160, only the parts Dangle uses: engine/three/make_three.py)\n */\n' + r.stdout
open(OUT, 'wb').write(js); json.dump({'parts': parts, 'all': sorted(allx)}, open(H + '/parts.json', 'w'), separators=(',', ':'))
print(len(parts), 'of', len(allx), 'parts,', n, 'shader texts from the release,', len(js), 'bytes, was', os.path.getsize(PK + '/build/three.min.js'))
