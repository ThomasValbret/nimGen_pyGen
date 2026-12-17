#!/bin/sh
# Linux x86_64, espace local choisi par l'utilisateur.
set -eu
dest=${1:?Indiquer un nouveau répertoire absolu hors dépôt}
case "$dest" in /*) ;; *) exit 2 ;; esac
test "$(uname -sm)" = "Linux x86_64"
mkdir "$dest"
cd "$dest"
python3 -c 'import sys; assert sys.version_info >= (3,11)'
python3 -m venv python
python/bin/python -m pip install numpy==2.3.5 scipy==1.17.0
curl -fsSLO https://nim-lang.org/download/nim-2.2.6-linux_x64.tar.xz
echo '38b8407f87d78bd207390051e4c76f38a45d0a26983cb262017c899b56ad8d06  nim-2.2.6-linux_x64.tar.xz' | sha256sum -c -
tar xf nim-2.2.6-linux_x64.tar.xz
echo 'echo 6 * 7' > hello.nim
nim-2.2.6/bin/nim c -r --nimcache:cache hello.nim
python/bin/python -c 'import numpy, scipy; print(numpy.multiply(6,7))'
printf 'PATH="%s/python/bin:%s/nim-2.2.6/bin:$PATH"; export PATH\n' "$dest" "$dest"
