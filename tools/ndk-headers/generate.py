#!/usr/bin/env python3

import argparse
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SOURCES = REPO_ROOT / 'submodules/aosp'

ARCHIVES = {
    'bionic-include': ('bionic', 'libc/include'),
    'bionic-uapi': ('bionic', 'libc/kernel/uapi'),
    'bionic-kernel': ('bionic', 'libc/kernel/android'),
    'native-opengl': ('frameworks/native', 'opengl/include'),
    'native-include': ('frameworks/native', 'include'),
    'native-nativewindow': ('frameworks/native', 'libs/nativewindow/include'),
    'native-arect': ('frameworks/native', 'libs/arect/include'),
    'native-binder': ('frameworks/native', 'libs/binder/ndk/include_ndk'),
    'base-midi': ('frameworks/base', 'media/native/midi/include'),
    'av-camera': ('frameworks/av', 'camera/ndk/include'),
    'av-media': ('frameworks/av', 'media/ndk/include'),
    'av-aaudio': ('frameworks/av', 'media/libaaudio/include'),
    'wilhelm': ('frameworks/wilhelm', 'include'),
    'vulkan': ('external/vulkan-headers', 'include'),
    'openxr': ('external/openxr-sdk', 'include'),
    'icu': ('external/icu', 'libicu/ndk_headers'),
    'nativehelper-jni': ('libnativehelper', 'include_jni'),
    'nativehelper-android': ('libnativehelper', 'include'),
    'neuralnetworks': ('packages/modules/NeuralNetworks', 'runtime/include'),
    'npumanager': ('packages/modules/NpuManager', 'ndk/include'),
    'logging': ('system/logging', 'liblog/include'),
    'core': ('system/core', 'libsync/include'),
}

RAW_FILES = {
    'zlib.h': ('external/zlib', 'zlib.h'),
    'zconf.h': ('external/zlib', 'zconf.h'),
    'libunwind.h': ('toolchain/llvm-project', 'libunwind/include/libunwind.h'),
    '__libunwind_config.h': ('toolchain/llvm-project', 'libunwind/include/__libunwind_config.h'),
}

NDK_VERSION_HEADER = '''#pragma once

/**
 * Set to 1 if this is an NDK, unset otherwise. See
 * https://android.googlesource.com/platform/bionic/+/master/docs/defines.md.
 */
#define __ANDROID_NDK__ 1

/**
 * Major version of this NDK.
 *
 * For example: 16 for r16.
 */
#define __NDK_MAJOR__ 31

/**
 * Minor version of this NDK.
 *
 * For example: 0 for r16 and 1 for r16b.
 */
#define __NDK_MINOR__ 0

/**
 * Set to 0 if this is a release build, or 1 for beta 1,
 * 2 for beta 2, and so on.
 */
#define __NDK_BETA__ 1

/**
 * Build number for this NDK.
 *
 * For a local development build of the NDK, this is 0.
 */
#define __NDK_BUILD__ 16996043

/**
 * Set to 1 if this is a canary build, 0 if not.
 */
#define __NDK_CANARY__ 0
'''


def copy_h(source, destination, subdirectory='', only_top=None, skip_top=(), keep=None):
    root = source / subdirectory if subdirectory else source
    for path in root.rglob('*'):
        if not path.is_file() or path.suffix != '.h':
            continue
        relative = path.relative_to(root)
        if only_top is not None and relative.parts[0] not in only_top:
            continue
        if relative.parts[0] in skip_top:
            continue
        if keep is not None and path.name not in keep:
            continue
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def copy_file(source, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, destination)


def replace_exact(path, old, new):
    text = path.read_text()
    if old not in text:
        raise ValueError(f'expected text not found in {path}')
    path.write_text(text.replace(old, new, 1))


def replace_all(path, old, new):
    text = path.read_text()
    if old not in text:
        raise ValueError(f'expected text not found in {path}')
    path.write_text(text.replace(old, new))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', required=True)
    args = parser.parse_args()

    output = Path(args.output)
    sources = DEFAULT_SOURCES

    repos = sorted(
        {repo for repo, _ in ARCHIVES.values()} |
        {repo for repo, _ in RAW_FILES.values()}
    )
    missing = [repo for repo in repos if not (sources / repo).is_dir()]
    if missing:
        raise SystemExit('missing AOSP submodules:\n  ' + '\n  '.join(missing) +
                         '\nrun: git submodule update --init --depth 1')

    roots = {name: sources / repo / path for name, (repo, path) in ARCHIVES.items()}

    if output.exists():
        shutil.rmtree(output)
    output.mkdir(parents=True)

    for name, (repo, path) in RAW_FILES.items():
        copy_file(sources / repo / path, output / name)

    bionic_include = roots['bionic-include']
    bionic_uapi = roots['bionic-uapi']
    bionic_kernel = roots['bionic-kernel']

    copy_h(bionic_include, output)
    copy_h(
        bionic_uapi,
        output,
        skip_top={'asm-arm', 'asm-arm64', 'asm-riscv', 'asm-x86', 'cxl', 'fwctl', 'regulator'},
    )
    copy_h(bionic_uapi / 'asm-arm64' / 'asm', output / 'aarch64-linux-android' / 'asm')
    copy_h(bionic_uapi / 'asm-arm' / 'asm', output / 'arm-linux-androideabi' / 'asm')
    copy_h(bionic_uapi / 'asm-riscv' / 'asm', output / 'riscv64-linux-android' / 'asm')
    copy_h(bionic_uapi / 'asm-x86' / 'asm', output / 'i686-linux-android' / 'asm')
    copy_h(bionic_uapi / 'asm-x86' / 'asm', output / 'x86_64-linux-android' / 'asm')
    copy_h(bionic_kernel / 'uapi', output)
    copy_h(bionic_kernel / 'scsi', output)

    copy_h(roots['native-opengl'], output, only_top={'EGL', 'GLES', 'GLES2', 'GLES3', 'KHR'})
    copy_h(roots['native-include'], output / 'android', 'android')
    copy_h(roots['native-nativewindow'], output / 'android', 'android')
    copy_h(roots['native-arect'], output / 'android', 'android')
    copy_h(roots['native-binder'], output / 'android', 'android')
    copy_h(roots['base-midi'], output / 'amidi', 'amidi')
    copy_h(roots['av-camera'], output / 'camera', 'camera')
    copy_h(roots['av-media'], output / 'media', 'media')
    copy_h(roots['av-aaudio'], output / 'aaudio', 'aaudio', keep={'AAudio.h'})
    copy_h(roots['wilhelm'], output / 'SLES', 'SLES')
    copy_h(roots['wilhelm'], output / 'OMXAL', 'OMXAL')
    copy_h(roots['vulkan'], output / 'vulkan', 'vulkan')
    copy_h(roots['vulkan'], output / 'vk_video', 'vk_video')
    copy_h(roots['openxr'], output / 'openxr', 'openxr')
    copy_h(roots['icu'], output)
    copy_h(roots['nativehelper-jni'], output)
    copy_h(roots['nativehelper-android'], output / 'android', 'android', keep={'file_descriptor_jni.h'})
    copy_h(roots['neuralnetworks'], output / 'android', keep={'NeuralNetworks.h', 'NeuralNetworksTypes.h'})
    copy_h(roots['npumanager'], output / 'android' / 'npumanager', 'android/npumanager')
    copy_h(roots['logging'], output / 'android', 'android', keep={'log.h', 'log_macros.h'})
    copy_file(roots['core'] / 'ndk' / 'sync.h', output / 'android' / 'sync.h')

    replace_all(
        output / 'android' / 'file_descriptor_jni.h',
        'JNIEXPORT ',
        '',
    )
    replace_exact(
        output / 'jni.h',
        '    __attribute__((no_stack_protector))\n',
        '',
    )
    replace_exact(
        output / 'jni.h',
        '#ifdef _WIN32\n'
        '#define JNIIMPORT  __declspec(dllimport)\n'
        '#define JNIEXPORT  __declspec(dllexport)\n'
        '#else\n'
        '#define JNIIMPORT\n'
        '#define JNIEXPORT  __attribute__ ((visibility ("default")))\n'
        '#endif\n',
        '#define JNIIMPORT\n'
        '#define JNIEXPORT  __attribute__ ((visibility ("default")))\n',
    )
    replace_exact(
        output / 'uchar.h',
        '#if !defined(__cplusplus)\n'
        '/** The UTF-16 character type. */\n',
        '#if !defined(__cpp_char8_t)\n'
        '/** The UTF-8 character type. */\n'
        'typedef unsigned char char8_t;\n'
        '#endif\n'
        '\n'
        '#if !defined(__cpp_unicode_characters)\n'
        '/** The UTF-16 character type. */\n',
    )

    (output / 'android' / 'ndk-version.h').write_text(NDK_VERSION_HEADER)

    print(f'generated {sum(1 for path in output.rglob("*") if path.is_file())} headers in {output}')


if __name__ == '__main__':
    main()
