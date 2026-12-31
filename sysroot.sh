#!/usr/bin/env bash

set -eu

declare -r debian_sysroot_tarball='/var/tmp/sysroot.tar.xz'

declare -r mipsel_sysroot='/var/tmp/mipsel-unknown-linux-gnu2.31'
declare -r mips64_sysroot='/var/tmp/mips64el-unknown-linux-gnuabi642.31'

declare -ra targets=(
	'aarch64-unknown-linux-android'
	# 'riscv64-unknown-linux-android'
	'armv7-unknown-linux-androideabi'
	# 'armv5-unknown-linux-androideabi'
	'x86_64-unknown-linux-android'
	'i686-unknown-linux-android'
	# 'mipsel-unknown-linux-android'
	# 'mips64el-unknown-linux-android'
)

declare -r versions=(
	'14'
	'15'
	'16'
	'17'
	'18'
	'19'
	'20'
	'21'
	'22'
	'23'
	'24'
	'25'
	'26'
	'27'
	'28'
	'29'
	'30'
	'31'
	'32'
	'33'
	'34'
	'35'
	'36'
	'37'
	'38'
)

declare -rA minimum_versions=(
	['aarch64-unknown-linux-android']='21'
	['riscv64-unknown-linux-android']='36'
	['armv7-unknown-linux-androideabi']='14'
	['armv5-unknown-linux-androideabi']='14'
	['x86_64-unknown-linux-android']='21'
	['i686-unknown-linux-android']='14'
	['mipsel-unknown-linux-android']='14'
	['mips64el-unknown-linux-android']='21'
)

declare -r headers_directory='/var/tmp/ndk-headers'

declare -r bionic_static_directory='/var/tmp/bionic-static'
declare -r bionic_static_sources='/var/tmp/bionic-static-src'
declare -r bionic_directory="${bionic_static_sources}/bionic"

declare -r include_dir="${headers_directory}/include"

declare -r workdir="${PWD}"

declare -r aosp_sources="${workdir}/submodules/aosp"

if ! [ -f "${headers_directory}/.stamp" ] || ! [ -f "${include_dir}/android/ndk-version.h" ]; then
	make -C "${workdir}/tools/ndk-headers" OUT="${include_dir}"
	
	patch \
		--directory="${include_dir}" \
		--strip='1' \
		--input="${workdir}/patches/0001-Android-NDK-headers.patch"
	
	mv "${include_dir}/sys/cdefs.h" './cdefs.h'
	
	while read file; do
		sed \
			--in-place \
			--expression 's/__INTRODUCED_IN(9)/__INTRODUCED_IN_API_G__/g; s/__INTRODUCED_IN(__ANDROID_API_G__)/__INTRODUCED_IN_API_G__/g' \
			--expression 's/__INTRODUCED_IN(14)/__INTRODUCED_IN_API_I__/g; s/__INTRODUCED_IN(__ANDROID_API_I__)/__INTRODUCED_IN_API_I__/g' \
			--expression 's/__INTRODUCED_IN(16)/__INTRODUCED_IN_API_J__/g; s/__INTRODUCED_IN(__ANDROID_API_J__)/__INTRODUCED_IN_API_J__/g' \
			--expression 's/__INTRODUCED_IN(17)/__INTRODUCED_IN_API_J_MR1__/g; s/__INTRODUCED_IN(__ANDROID_API_J_MR1__)/__INTRODUCED_IN_API_J_MR1__/g' \
			--expression 's/__INTRODUCED_IN(18)/__INTRODUCED_IN_API_J_MR2__/g; s/__INTRODUCED_IN(__ANDROID_API_J_MR2__)/__INTRODUCED_IN_API_J_MR2__/g' \
			--expression 's/__INTRODUCED_IN(19)/__INTRODUCED_IN_API_K__/g; s/__INTRODUCED_IN(__ANDROID_API_K__)/__INTRODUCED_IN_API_K__/g' \
			--expression 's/__INTRODUCED_IN(21)/__INTRODUCED_IN_API_L__/g; s/__INTRODUCED_IN(__ANDROID_API_L__)/__INTRODUCED_IN_API_L__/g' \
			--expression 's/__INTRODUCED_IN(22)/__INTRODUCED_IN_API_L_MR1__/g; s/__INTRODUCED_IN(__ANDROID_API_L_MR1__)/__INTRODUCED_IN_API_L_MR1__/g' \
			--expression 's/__INTRODUCED_IN(23)/__INTRODUCED_IN_API_M__/g; s/__INTRODUCED_IN(__ANDROID_API_M__)/__INTRODUCED_IN_API_M__/g' \
			--expression 's/__INTRODUCED_IN(24)/__INTRODUCED_IN_API_N__/g; s/__INTRODUCED_IN(__ANDROID_API_N__)/__INTRODUCED_IN_API_N__/g' \
			--expression 's/__INTRODUCED_IN(25)/__INTRODUCED_IN_API_N_MR1__/g; s/__INTRODUCED_IN(__ANDROID_API_N_MR1__)/__INTRODUCED_IN_API_N_MR1__/g' \
			--expression 's/__INTRODUCED_IN(26)/__INTRODUCED_IN_API_O__/g; s/__INTRODUCED_IN(__ANDROID_API_O__)/__INTRODUCED_IN_API_O__/g' \
			--expression 's/__INTRODUCED_IN(27)/__INTRODUCED_IN_API_O_MR1__/g; s/__INTRODUCED_IN(__ANDROID_API_O_MR1__)/__INTRODUCED_IN_API_O_MR1__/g' \
			--expression 's/__INTRODUCED_IN(28)/__INTRODUCED_IN_API_P__/g; s/__INTRODUCED_IN(__ANDROID_API_P__)/__INTRODUCED_IN_API_P__/g' \
			--expression 's/__INTRODUCED_IN(29)/__INTRODUCED_IN_API_Q__/g; s/__INTRODUCED_IN(__ANDROID_API_Q__)/__INTRODUCED_IN_API_Q__/g' \
			--expression 's/__INTRODUCED_IN(30)/__INTRODUCED_IN_API_R__/g; s/__INTRODUCED_IN(__ANDROID_API_R__)/__INTRODUCED_IN_API_R__/g' \
			--expression 's/__INTRODUCED_IN(31)/__INTRODUCED_IN_API_S__/g; s/__INTRODUCED_IN(__ANDROID_API_S__)/__INTRODUCED_IN_API_S__/g' \
			--expression 's/__INTRODUCED_IN(32)/__INTRODUCED_IN_API_S_V2__/g; s/__INTRODUCED_IN(__ANDROID_API_S_V2__)/__INTRODUCED_IN_API_S_V2__/g' \
			--expression 's/__INTRODUCED_IN(33)/__INTRODUCED_IN_API_T__/g; s/__INTRODUCED_IN(__ANDROID_API_T__)/__INTRODUCED_IN_API_T__/g' \
			--expression 's/__INTRODUCED_IN(34)/__INTRODUCED_IN_API_U__/g; s/__INTRODUCED_IN(__ANDROID_API_U__)/__INTRODUCED_IN_API_U__/g' \
			--expression 's/__INTRODUCED_IN(35)/__INTRODUCED_IN_API_V__/g; s/__INTRODUCED_IN(__ANDROID_API_V__)/__INTRODUCED_IN_API_V__/g' \
			--expression 's/__INTRODUCED_IN(36)/__INTRODUCED_IN_API_W__/g; s/__INTRODUCED_IN(__ANDROID_API_W__)/__INTRODUCED_IN_API_W__/g' \
			--expression 's/__INTRODUCED_IN(37)/__INTRODUCED_IN_API_X__/g; s/__INTRODUCED_IN(__ANDROID_API_X__)/__INTRODUCED_IN_API_X__/g' \
			--expression 's/__INTRODUCED_IN(38)/__INTRODUCED_IN_API_Y__/g; s/__INTRODUCED_IN(__ANDROID_API_Y__)/__INTRODUCED_IN_API_Y__/g' \
			--expression 's/ __attribute__((__nomerge__))//g' \
			--expression '/#pragma clang/d' \
			"${file}"
	done <<< "$(find "${include_dir}" -type 'f')"
	
	python -B "${workdir}/tools/add_nonnull_attrs.py" "${include_dir}"
	
	python \
		-B \
		"${workdir}/tools/add_throw_attrs.py" \
		"${include_dir}" \
		"${workdir}/tools/thrown/__throw.json" \
		"${workdir}/tools/thrown/__thrownl.json" \
		"${workdir}/tools/thrown/none.json"
	
	while read file; do
		sed \
			--in-place \
			--expression 's/ _Nonnull / /g; s/ _Nonnull,/,/g; s/_Nonnull)/)/g; s/\[_Nonnull /\[/g; s/ _Nonnull\*/\*/g; s/ \*_Nonnull/\*/g; s/\[_Nonnull\]/\[\]/g; s/\*_Nonnull /\*/g; s/\* _Nonnull/\*/g' \
			--expression 's/ _Nullable / /g; s/ _Nullable,/,/g; s/_Nullable)/)/g; s/\[_Nullable /\[/g; s/ _Nullable\*/\*/g; s/ \*_Nullable/\*/g; s/\[_Nullable\]/\[\]/g; s/\*_Nullable /\*/g; s/\* _Nullable/\*/g' \
			--expression 's/ _Null_unspecified / /g; s/ _Null_unspecified,/,/g; s/_Null_unspecified)/)/g; s/\[_Null_unspecified /\[/g; s/ _Null_unspecified\*/\*/g; s/ \*_Null_unspecified/\*/g; s/\[_Null_unspecified\]/\[\]/g; s/\*_Null_unspecified /\*/g; s/\* _Null_unspecified/\*/g' \
			--expression 's/ __BIONIC_COMPLICATED_NULLNESS / /g; s/ __BIONIC_COMPLICATED_NULLNESS,/,/g; s/__BIONIC_COMPLICATED_NULLNESS)/)/g; s/\[__BIONIC_COMPLICATED_NULLNESS /\[/g; s/ __BIONIC_COMPLICATED_NULLNESS\*/\*/g; s/ \*__BIONIC_COMPLICATED_NULLNESS/\*/g; s/\[__BIONIC_COMPLICATED_NULLNESS\]/\[\]/g; s/\*__BIONIC_COMPLICATED_NULLNESS /\*/g; s/\* __BIONIC_COMPLICATED_NULLNESS/\*/g' \
			--expression 's/ __attribute__((__nomerge__))//g' \
			--expression 's/(\* /(*/g' \
			--expression 's/void\* \*/void**/g' \
			--expression 's/char\* \*/char**/g' \
			"${file}"
		
		sed \
			--in-place \
			--regexp-extended \
			--expression 's/\s*__NOEXCEPT\s*__NOEXCEPT/__NOEXCEPT/g' \
			--expression 's/\s*__NOEXCEPT\s*__RENAME\(([^)]*)\)/ __REDIRECT_NOEXCEPT(\1)/g' \
			--expression 's/\s*__NOEXCEPT\s*__RENAME_IF_FILE_OFFSET64\(([^)]*)\)/ __REDIRECT_LFS_NOEXCEPT(\1)/g' \
			--expression 's/\s*__NOEXCEPTNL\s*__RENAME\(([^)]*)\)/ __REDIRECT_NOEXCEPTNL(\1)/g' \
			--expression 's/\s*__NOEXCEPTNL\s*__RENAME_IF_FILE_OFFSET64\(([^)]*)\)/ __REDIRECT_LFS_NOEXCEPTNL(\1)/g' \
			--expression 's/\)__NOEXCEPT\s*;/) __NOEXCEPT;/g' \
			"${file}"
	done <<< "$(find "${include_dir}" -type 'f')"
	
	mv './cdefs.h' "${include_dir}/sys/cdefs.h"
	
	touch "${headers_directory}/.stamp"
	
	patch \
		--directory="${workdir}/submodules/freebsd" \
		--strip='1' \
		--input="${workdir}/patches/0001-Adapt-FreeBSD-gmon-for-Android.patch"
fi

if ! [ -f "${debian_sysroot_tarball}" ]; then
	curl \
		--url 'https://github.com/AmanoTeam/debian-sysroot/releases/latest/download/mipsel-unknown-linux-gnu2.31.tar.xz' \
		--retry '30' \
		--retry-delay '0' \
		--retry-all-errors \
		--retry-max-time '0' \
		--location \
		--silent \
		--output "${debian_sysroot_tarball}"
	
	tar \
		--directory="$(dirname "${mipsel_sysroot}")" \
		--extract \
		--file="${debian_sysroot_tarball}"
	
	curl \
		--url 'https://github.com/AmanoTeam/debian-sysroot/releases/latest/download/mips64el-unknown-linux-gnuabi642.31.tar.xz' \
		--retry '30' \
		--retry-delay '0' \
		--retry-all-errors \
		--retry-max-time '0' \
		--location \
		--silent \
		--output "${debian_sysroot_tarball}"
	
	tar \
		--directory="$(dirname "${mips64_sysroot}")" \
		--extract \
		--file="${debian_sysroot_tarball}"
	
	sed \
		--in-place \
		's/ sigaction / __kernel_sigaction /g' \
		"${mips64_sysroot}/include/asm/signal.h" \
		"${mipsel_sysroot}/include/asm/signal.h"
	
	mkdir "${include_dir}/mips64el-linux-android"
	mkdir "${include_dir}/mipsel-linux-android"
	
	cp --recursive "${mips64_sysroot}/include/asm" "${include_dir}/mips64el-linux-android"
	cp --recursive "${mipsel_sysroot}/include/asm" "${include_dir}/mipsel-linux-android"
	
	patch \
		--directory="${include_dir}/mipsel-linux-android" \
		--strip='1' \
		--input="${workdir}/patches/0001-Rename-SIOCGSTAMP-and-SIOCGSTAMPNS.patch"
	
	patch \
		--directory="${include_dir}/mips64el-linux-android" \
		--strip='1' \
		--input="${workdir}/patches/0001-Rename-SIOCGSTAMP-and-SIOCGSTAMPNS.patch"
		
		patch \
		--directory="${include_dir}/mipsel-linux-android" \
		--strip='1' \
		--input="${workdir}/patches/0001-Avoid-declaring-struct-flock.patch"
	
	patch \
		--directory="${include_dir}/mips64el-linux-android" \
		--strip='1' \
		--input="${workdir}/patches/0001-Avoid-declaring-struct-flock.patch"
fi

rm --recursive --force "${include_dir}/c++"

for directory in "${include_dir}/"*'-linux-android'*; do
	mv "${directory}" "${directory/-linux/-unknown-linux}" 
done

mv \
	"${include_dir}/arm-unknown-linux-androideabi" \
	"${include_dir}/armv7-unknown-linux-androideabi"

ln \
	--symbolic \
	--relative \
	"${include_dir}/armv7-unknown-linux-androideabi" \
	"${include_dir}/armv5-unknown-linux-androideabi"

declare tarball_filename='/var/tmp/include.tar.xz'

tar \
	--directory="$(dirname "${include_dir}")" \
	--create \
	--file=- \
	"$(basename "${include_dir}")" |
		xz \
			--compress \
			-9 > "${tarball_filename}"

sha256sum "${tarball_filename}" | sed 's|/var/tmp/||' > "${tarball_filename}.sha256"

mkdir --parents "${bionic_static_directory}" "${bionic_static_sources}"

python3 "${workdir}/tools/bionic-static/generate.py" \
	--out "${bionic_static_directory}" \
	--src "${bionic_static_sources}" \
	--headers "${include_dir}" \
	--targets 'aarch64,arm,x86_64,x86' \
	--api '38'

mkdir '/var/tmp/bionic-libraries'

for target in "${targets[@]}"; do
	declare triplet="${target}"

	if [ "${target}" = 'armv5-unknown-linux-androideabi' ]; then
		triplet='armv7-unknown-linux-androideabi'
	fi

	declare library_directory="${bionic_static_directory}/${triplet}/lib"

	if ! [ -d "${library_directory}" ]; then
		echo "missing static libraries for ${triplet}" >&2
		exit '1'
	fi

	declare minimum_version="${minimum_versions[${target}]}"

	for version in "${versions[@]}"; do
		if (( version < minimum_version )); then
			continue
		fi

		echo "${target}${version}"

		declare sysroot_directory="/var/tmp/bionic-libraries/${target}${version}"

		rm --recursive --force "${sysroot_directory}"

		mkdir --parent "${sysroot_directory}/lib"

		cp "${library_directory}/"lib{c,dl,m,z}.a "${sysroot_directory}/lib"
		cp "${library_directory}/libm_for_native_bridge.a" "${sysroot_directory}/lib"
	done
done

rm --recursive --force "${PINO_HOME}/include"
cp --recursive "${include_dir}" "${PINO_HOME}"

# Build the CRT objects with our own GCC drivers instead of reusing the NDK's
# clang-built ones, for every sysroot directory staged above.
make -C "${workdir}/tools/crt" BIONIC_DIR="${bionic_directory}" OUT='/var/tmp/bionic-libraries'

# Build the stub shared libraries the same way AOSP generates them for the NDK
# (ndkstubgen + the libraries' map files), overwriting the NDK-copied ones.
declare -r ndk_stubs_directory="${workdir}/tools/ndk-stubs"
declare -r api_levels_file="${aosp_sources}/build/soong/android/api_levels.go"

if ! [ -f "${api_levels_file}" ]; then
	echo "missing AOSP submodules; run: git submodule update --init --depth 1" >&2
	exit '1'
fi

python3 - "${api_levels_file}" "${ndk_stubs_directory}/api-map.json" <<'PY'
import json
import re
import sys

source = open(sys.argv[1]).read()
section = source.split('func getApiLevelsMapReleasedVersions', 1)[1].split('func ', 1)[0]
pairs = re.findall(r'"([^"]+)":\s*(\d+)', section)

with open(sys.argv[2], 'w') as output:
    json.dump(dict(pairs), output, indent=2)
    output.write('\n')
PY

make -C "${workdir}/tools/ndk-stubs" \
	BIONIC_DIR="${bionic_directory}" \
	OUT='/var/tmp/bionic-libraries'

declare tarball_filename='/var/tmp/lib.tar.xz'

cd '/var/tmp/bionic-libraries'

cp \
	--recursive \
	'aarch64-unknown-linux-android21' \
	'aarch64-unknown-linux-android'

cp \
	--recursive \
	'armv5-unknown-linux-androideabi14' \
	'armv5-unknown-linux-androideabi' || true

cp \
	--recursive \
	'armv7-unknown-linux-androideabi14' \
	'armv7-unknown-linux-androideabi'

cp \
	--recursive \
	'i686-unknown-linux-android14' \
	'i686-unknown-linux-android'

cp \
	--recursive \
	'mips64el-unknown-linux-android21' \
	'mips64el-unknown-linux-android' || true

cp \
	--recursive \
	'mipsel-unknown-linux-android14' \
	'mipsel-unknown-linux-android' || true

cp \
	--recursive \
	'riscv64-unknown-linux-android36' \
	'riscv64-unknown-linux-android' || true

cp \
	--recursive \
	'x86_64-unknown-linux-android21' \
	'x86_64-unknown-linux-android'

for target in "${targets[@]}"; do
	make -C "${workdir}/tools/stubs" clean
	make -C "${workdir}/tools/stubs" CC="${target}-gcc"
	
	cp "${workdir}/tools/stubs/lib"*'.a' "${target}/lib"
done

tar \
	--create \
	--file=- \
	*'-unknown-'* |
		xz \
			--compress \
			-9 > "${tarball_filename}"

sha256sum "${tarball_filename}" | sed 's|/var/tmp/||' > "${tarball_filename}.sha256"

unlink "${debian_sysroot_tarball}"

