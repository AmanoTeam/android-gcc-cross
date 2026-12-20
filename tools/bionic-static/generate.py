#!/usr/bin/env python3
"""
Bionic static library generator.
Stages pinned AOSP submodules, patches them, builds bp2ninja, and generates static libraries.
"""

import argparse
import os
import re
import shutil
import subprocess
import time
import urllib.request
from pathlib import Path
from typing import NamedTuple

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCES = REPO_ROOT / 'submodules/aosp'

SOURCES = (
    'bionic',
    'system/core',
    'system/logging',
    'external/scudo',
    'external/gwp_asan',
    'external/arm-optimized-routines',
    'external/llvm-libc',
    'external/jemalloc_new',
    'external/zlib',
    'external/google-highway',
)

BP2NINJA_URL = 'https://github.com/shadichy/bp2ninja/archive/06121ae9944884ef43209a8a13c3e8c19bb6617a.tar.gz'
BP2NINJA_DIR = 'bp2ninja-06121ae9944884ef43209a8a13c3e8c19bb6617a'
BP2NINJA_PATCHES = ('bp2ninja-generator.patch', 'bp2ninja-cc.patch', 'bp2ninja-test.patch')

ARCH_MAP = {
    'aarch64': ('arm64', 'lib64'),
    'arm': ('arm', 'lib'),
    'x86_64': ('x86_64', 'lib64'),
    'x86': ('x86', 'lib'),
}

TRIPLET_MAP = {
    'aarch64': 'aarch64-unknown-linux-android',
    'arm': 'armv7-unknown-linux-androideabi',
    'x86_64': 'x86_64-unknown-linux-android',
    'x86': 'i686-unknown-linux-android',
}

KERNEL_ASM = {
    'aarch64': 'asm-arm64',
    'arm': 'asm-arm',
    'x86_64': 'asm-x86',
    'x86': 'asm-x86',
}

LIBS = ('libc.a', 'libm.a', 'libdl.a', 'libz.a')


class BuildConfig(NamedTuple):
    cc: str
    cxx: str
    ld: str
    cflags: str
    cppflags: str
    asflags: str


def download(url, dest, retries=3):
    dest.parent.mkdir(parents=True, exist_ok=True)
    for attempt in range(retries):
        try:
            request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
            with urllib.request.urlopen(request, timeout=120) as response, dest.open('wb') as output:
                shutil.copyfileobj(response, output)
            return
        except Exception:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)


def extract_tar(tar_path, dest):
    dest.mkdir(parents=True, exist_ok=True)
    subprocess.run(['tar', 'xzf', str(tar_path), '-C', str(dest)], check=True)


def stage_sources(sources_dir, src_dir):
    src_dir.mkdir(parents=True, exist_ok=True)

    for repo in SOURCES:
        source = sources_dir / repo
        if not (source / '.git').exists():
            raise SystemExit(f'missing AOSP submodule: {source}\n'
                             'run: git submodule update --init --depth 1')

        target = src_dir / repo
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True)

        archive = subprocess.run(
            ['git', '-C', str(source), 'archive', '--format=tar', 'HEAD'],
            check=True, stdout=subprocess.PIPE,
        ).stdout
        subprocess.run(['tar', '-x', '-C', str(target)], input=archive, check=True)


def apply_bionic_patch(src_dir, patches_dir):
    for patch_file in sorted(patches_dir.glob('0*.patch')):
        forward = subprocess.run(['git', 'apply', '--check', str(patch_file)],
                                 cwd=src_dir, capture_output=True, text=True)
        if forward.returncode == 0:
            subprocess.run(['git', 'apply', str(patch_file)], cwd=src_dir, check=True)
            continue
        reverse = subprocess.run(['git', 'apply', '--reverse', '--check', str(patch_file)],
                                 cwd=src_dir, capture_output=True, text=True)
        if reverse.returncode != 0:
            raise RuntimeError(f'failed to apply {patch_file.name}:\n{forward.stderr}')


def build_bp2ninja(src_dir, patches_dir):
    binary = src_dir / 'bin' / 'bp2ninja'
    if binary.exists():
        return binary

    for name in BP2NINJA_PATCHES:
        patch = patches_dir / name
        if patch.exists():
            subprocess.run(['patch', '-p1', '-i', str(patch)], cwd=src_dir, check=True)

    subprocess.run(['go', 'build', '-o', 'bin/bp2ninja', './cmd/bp2ninja'], cwd=src_dir, check=True)
    return binary


def find_compiler(triplet, kind):
    pattern = re.compile(rf'{re.escape(triplet)}(\d+)-{re.escape(kind)}')
    versions = []
    for directory in os.environ.get('PATH', '').split(os.pathsep):
        path = Path(directory)
        if path.is_dir():
            for entry in path.iterdir():
                match = pattern.fullmatch(entry.name)
                if match and entry.is_file():
                    versions.append((int(match.group(1)), entry))
    if versions:
        return str(max(versions, key=lambda item: item[0])[1])
    return shutil.which(f'{triplet}-{kind}')


def build_config(headers, arch, src_dir, bionic_dir):
    triplet = TRIPLET_MAP[arch]
    cc = find_compiler(triplet, 'gcc')
    cxx = find_compiler(triplet, 'g++')
    ld = find_compiler(triplet, 'ld') or cc
    if not cc or not cxx:
        raise SystemExit(f'no Pino toolchain wrapper found for {triplet}')
    compat = Path(__file__).resolve().parent / 'compat'
    includes = [
        f'-include {compat / "clang_builtins.h"}',
        f'-isystem {compat}',
    ]
    if headers:
        includes.append(f'-isystem {headers}')
    includes.append(f'-isystem {bionic_dir}/libc/include')

    includes += [
        f'-isystem {bionic_dir}/libc/kernel/uapi',
        f'-isystem {bionic_dir}/libc/kernel/uapi/{KERNEL_ASM[arch]}',
        f'-isystem {bionic_dir}/libc/kernel/android/uapi',
        f'-isystem {bionic_dir}/libc/async_safe/include',
        f'-isystem {bionic_dir}/libc/platform',
        f'-isystem {bionic_dir}/libc/system_properties/include',
        f'-isystem {bionic_dir}/libstdc++/include',
        f'-isystem {src_dir}/system/core/libcutils/include',
        f'-isystem {src_dir}/system/logging/liblog/include',
        f'-isystem {src_dir}/system/core/property_service/libpropertyinfoparser/include',
        f'-isystem {src_dir}/external/google-highway',
        f'-isystem {src_dir}/include',
    ]

    extra_cflags = []
    extra_cppflags = []
    asflags = ''
    if arch in ('arm', 'x86'):
        extra_cflags.append('-Wno-error=tautological-type-limit-compare')
    if arch == 'arm':
        arm_flags = ['-march=armv7-a', '-mfloat-abi=softfp', '-mfpu=neon', '-marm']
        extra_cflags += ['-g', *arm_flags]
        extra_cppflags += ['-g', *arm_flags]
        asflags = ' '.join(arm_flags)

    base = ' '.join(includes)
    common = '-fno-exceptions -fno-rtti -funwind-tables'
    cflags = f'{base} -Wno-error -Wno-unused-parameter -Wno-macro-redefined -std=gnu11 {common} -mandroid-version-min=99 -Wno-error=type-limits'
    cppflags = f'{base} -std=gnu++20 {common} -Wno-changes-meaning -Wno-error=type-limits'
    if extra_cflags:
        cflags += ' ' + ' '.join(extra_cflags)
    if extra_cppflags:
        cppflags += ' ' + ' '.join(extra_cppflags)

    return BuildConfig(cc, cxx, ld, cflags, cppflags, asflags)


def generate_ninja(bp2ninja, src_dir, bionic_dir, out_dir, arch, api, config):
    bp2arch, libdir = ARCH_MAP[arch]
    bps = [
        bionic_dir / 'libc/Android.bp',
        bionic_dir / 'libm/Android.bp',
        bionic_dir / 'libdl/Android.bp',
        src_dir / 'external/scudo/Android.bp',
        src_dir / 'external/gwp_asan/Android.bp',
        src_dir / 'external/arm-optimized-routines/Android.bp',
        src_dir / 'external/llvm-libc/Android.bp',
        src_dir / 'external/jemalloc_new/Android.bp',
        src_dir / 'external/zlib/Android.bp',
        src_dir / 'system/core/property_service/libpropertyinfoparser/Android.bp',
    ]

    ninja_file = out_dir / f'build-{bp2arch}.ninja'
    build_dir = out_dir / f'out-{bp2arch}'

    bin_dir = out_dir / 'bin'
    bin_dir.mkdir(parents=True, exist_ok=True)
    version_script = bin_dir / 'generate-version-script'
    version_script.unlink(missing_ok=True)
    version_script.symlink_to(bionic_dir / 'tools/generate-version-script.py')
    version_script.chmod(0o755)

    env = os.environ.copy()
    env['PATH'] = f'{bin_dir}:{env["PATH"]}'

    cmd = [
        bp2ninja,
        '-bp', ','.join(map(str, bps)),
        '-top', str(src_dir),
        '-include-root', str(src_dir),
        '-o', str(ninja_file),
        '-out', str(build_dir),
        '-arch', bp2arch,
        '-api', str(api),
        '-cc', config.cc,
        '-cxx', config.cxx,
        '-ld', config.ld,
        '-cflags', config.cflags,
        '-cppflags', config.cppflags,
    ]
    if config.asflags:
        cmd += ['-asflags', config.asflags]
    subprocess.run(cmd, env=env, cwd=bionic_dir / 'libc', check=True)

    ninja_file.write_text(ninja_file.read_text().replace(' -mcrc', ''))

    return ninja_file, build_dir, libdir


def build_libs(ninja_file, build_dir, libdir, jobs, cwd):
    env = os.environ.copy()
    env['PATH'] = f'{build_dir.parent / "bin"}:{env["PATH"]}'
    targets = [str(build_dir / libdir / lib) for lib in LIBS]
    subprocess.run(['ninja', '-f', str(ninja_file), '-j', str(jobs), *targets],
                   cwd=cwd, env=env, check=True)


def stage_outputs(build_dir, libdir, out_dir, arch):
    source = build_dir / libdir
    target = out_dir / TRIPLET_MAP[arch] / 'lib'
    target.mkdir(parents=True, exist_ok=True)
    for lib in LIBS:
        shutil.copy2(source / lib, target / lib)
    shutil.copy2(source / 'libm.a', target / 'libm_for_native_bridge.a')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', default='/var/tmp/bionic-static', help='Output directory')
    parser.add_argument('--src', default='/var/tmp/bionic-static-src', help='Source directory')
    parser.add_argument('--targets', default='aarch64,arm,x86_64,x86', help='Comma-separated architectures')
    parser.add_argument('--jobs', type=int, default=os.cpu_count(), help='Parallel jobs')
    parser.add_argument('--api', type=int, default=38, help='Android API level for internal build')
    parser.add_argument('--headers', default=None, help='Prebuilt GCC-patched bionic headers')
    args = parser.parse_args()

    out_dir = Path(args.out)
    src_dir = Path(args.src)
    patches_dir = Path(__file__).parent / 'patches'

    for directory in (out_dir, src_dir):
        directory.mkdir(parents=True, exist_ok=True)

    stage_sources(DEFAULT_SOURCES, src_dir)

    bionic_dir = src_dir / 'bionic'
    if not bionic_dir.exists():
        bionic_dir = src_dir
    apply_bionic_patch(src_dir, patches_dir)

    bp2ninja_src = src_dir / 'bp2ninja'
    if not bp2ninja_src.exists():
        tar_path = src_dir / 'bp2ninja.tar.gz'
        if not tar_path.exists():
            download(BP2NINJA_URL, tar_path)
        extract_tar(tar_path, src_dir)
        shutil.move(src_dir / BP2NINJA_DIR, bp2ninja_src)
    bp2ninja = build_bp2ninja(bp2ninja_src, patches_dir)

    for arch in args.targets.split(','):
        print(f'\n=== Building {arch} ===')
        config = build_config(args.headers, arch, src_dir, bionic_dir)
        ninja_file, build_dir, libdir = generate_ninja(
            bp2ninja, src_dir, bionic_dir, out_dir, arch, args.api, config,
        )
        build_libs(ninja_file, build_dir, libdir, args.jobs, bionic_dir / 'libc')
        stage_outputs(build_dir, libdir, out_dir, arch)
        print(f'Done {arch} -> {out_dir}/{TRIPLET_MAP[arch]}/lib/')

    print('\nAll architectures built successfully!')
    print(f'Output in: {out_dir}/<triplet>/lib/')


if __name__ == '__main__':
    main()
