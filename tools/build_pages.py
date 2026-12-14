"""Build the static GitHub Pages site into ./docs (public/ + wasm compiler binaries + coding data)."""
import os
import shutil

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
docs = os.path.join(root, 'docs')
if os.path.isdir(docs):
    shutil.rmtree(docs)
shutil.copytree(os.path.join(root, 'public'), docs)
for f, to in [('clang', 'clang.wasm'), ('lld', 'lld.wasm'), ('memfs', 'memfs.wasm'), ('sysroot.tar', 'sysroot.tar')]:
    shutil.copy(os.path.join(root, 'vendor-wasm', f), os.path.join(docs, 'wasm', to))  # .wasm so servers send application/wasm
shutil.copy(os.path.join(root, 'data', 'coding_full.json'), os.path.join(docs, 'data', 'coding_pages.json'))
open(os.path.join(docs, '.nojekyll'), 'w').close()
print('built', docs)
