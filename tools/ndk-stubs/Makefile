OUT       ?= /var/tmp/bionic-libraries
AOSP_DIR  := $(abspath $(CURDIR)/../../submodules/aosp)
BIONIC_DIR ?= /var/tmp/bionic
GEN       ?= /var/tmp/ndk-stubs-gen
PY        ?= python3

LIBS ?= libc libm libdl libEGL libGLESv1_CM libGLESv2 libGLESv3 libandroid \
        libz liblog libjnigraphics libmediandk libOpenSLES libOpenMAXAL \
        libcamera2ndk libvulkan libaaudio libnativewindow libsync libamidi \
        libbinder_ndk libneuralnetworks libicu libnativehelper

ABIS ?= aarch64-unknown-linux-android armv7-unknown-linux-androideabi \
        i686-unknown-linux-android x86_64-unknown-linux-android

map_libc         := $(BIONIC_DIR)/libc/libc.map.txt
map_libm         := $(BIONIC_DIR)/libm/libm.map.txt
map_libdl        := $(BIONIC_DIR)/libdl/libdl.map.txt
map_libEGL       := $(AOSP_DIR)/frameworks/native/opengl/libs/libEGL.map.txt
map_libGLESv1_CM := $(AOSP_DIR)/frameworks/native/opengl/libs/libGLESv1_CM.map.txt
map_libGLESv2    := $(AOSP_DIR)/frameworks/native/opengl/libs/libGLESv2.map.txt
map_libGLESv3    := $(AOSP_DIR)/frameworks/native/opengl/libs/libGLESv3.map.txt
map_libandroid   := $(AOSP_DIR)/frameworks/base/native/android/libandroid.map.txt
map_libz         := $(AOSP_DIR)/external/zlib/libz.map.txt
map_liblog       := $(AOSP_DIR)/system/logging/liblog/liblog.map.txt
map_libjnigraphics := $(AOSP_DIR)/frameworks/base/native/graphics/jni/libjnigraphics.map.txt
map_libmediandk  := $(AOSP_DIR)/frameworks/av/media/ndk/libmediandk.map.txt
map_libOpenSLES  := $(AOSP_DIR)/frameworks/wilhelm/src/libOpenSLES.map.txt
map_libOpenMAXAL := $(AOSP_DIR)/frameworks/wilhelm/src/libOpenMAXAL.map.txt
map_libcamera2ndk := $(AOSP_DIR)/frameworks/av/camera/ndk/libcamera2ndk.map.txt
map_libvulkan    := $(AOSP_DIR)/frameworks/native/vulkan/libvulkan/libvulkan.map.txt
map_libaaudio    := $(AOSP_DIR)/frameworks/av/media/libaaudio/src/libaaudio.map.txt
map_libnativewindow := $(AOSP_DIR)/frameworks/native/libs/nativewindow/libnativewindow.map.txt
map_libsync      := $(AOSP_DIR)/system/core/libsync/libsync.map.txt
map_libamidi     := $(AOSP_DIR)/frameworks/base/media/native/midi/libamidi.map.txt
map_libbinder_ndk := $(AOSP_DIR)/frameworks/native/libs/binder/ndk/libbinder_ndk.map.txt
map_libneuralnetworks := $(AOSP_DIR)/packages/modules/NeuralNetworks/runtime/libneuralnetworks.map.txt
map_libicu       := $(AOSP_DIR)/external/icu/libicu/libicu.map.txt
map_libnativehelper := $(AOSP_DIR)/libnativehelper/libnativehelper.map.txt

first_version_libc         = 9
first_version_libm         = 9
first_version_libdl        = 9
first_version_libEGL       = 9
first_version_libGLESv1_CM = 9
first_version_libGLESv2    = 9
first_version_libGLESv3    = 18
first_version_libandroid   = 9
first_version_libz         = 9
first_version_liblog       = 9
first_version_libjnigraphics = 9
first_version_libmediandk  = 21
first_version_libOpenSLES  = 9
first_version_libOpenMAXAL = 14
first_version_libcamera2ndk = 24
first_version_libvulkan    = 24
first_version_libaaudio    = 26
first_version_libnativewindow = 26
first_version_libsync      = 26
first_version_libamidi     = 29
first_version_libbinder_ndk = 29
first_version_libneuralnetworks = 27
first_version_libicu       = 31
first_version_libnativehelper = 31

arch_aarch64-unknown-linux-android  = arm64
arch_armv7-unknown-linux-androideabi = arm
arch_i686-unknown-linux-android      = x86
arch_x86_64-unknown-linux-android    = x86_64

STUBGEN     := $(AOSP_DIR)/build/soong/cc/ndkstubgen/__init__.py
SYMBOLFILE  := $(AOSP_DIR)/build/soong/cc/symbolfile/__init__.py
API_MAP     := $(CURDIR)/api-map.json

sysroot_apis = $(shell ls -d $(OUT)/$(1)*[0-9] 2>/dev/null | sed 's|.*$(1)||' | sort -n)
apis_of = $(if $(APIS),$(APIS),$(call sysroot_apis,$(1)))

driver_api = $(shell for api in $(call apis_of,$(1)); do \
  if command -v $(1)$$api-gcc >/dev/null 2>&1; then echo $$api; break; fi; \
done)

CFLAGS := -O2 -fPIC -fno-builtin -fno-stack-protector -fno-unwind-tables

define STUB_GEN_RULE
$$(GEN)/$(1)$(2)/$(3).c: $(map_$(3)) $$(STUBGEN) $$(SYMBOLFILE)
	@mkdir -p $$(dir $$@)
	PYTHONPATH="$(AOSP_DIR)/build/soong/cc" $$(PY) $$(STUBGEN) --api $(2) --arch $(arch_$(1)) --api-map $$(API_MAP) \
	  $(map_$(3)) $$@ $$(GEN)/$(1)$(2)/$(3).script $$(GEN)/$(1)$(2)/$(3).list
endef

define STUB_SO_RULE
$$(OUT)/$(1)$(2)/lib/$(3).so: $$(GEN)/$(1)$(2)/$(3).c
	@mkdir -p $$(dir $$@)
	$(1)$(call driver_api,$(1))-gcc -shared -nostdlib -Wl,-soname,$(3).so \
	  -Wl,--version-script=$$(GEN)/$(1)$(2)/$(3).script $$(CFLAGS) -o $$@ $$<
endef

STUB_OBJS :=
$(foreach target,$(ABIS),\
  $(foreach api,$(call apis_of,$(target)),\
    $(foreach lib,$(LIBS),\
      $(if $(shell test $(api) -ge $(first_version_$(lib)) && echo y),\
        $(eval STUB_OBJS += $(OUT)/$(target)$(api)/lib/$(lib).so) \
        $(eval $(call STUB_GEN_RULE,$(target),$(api),$(lib))) \
        $(eval $(call STUB_SO_RULE,$(target),$(api),$(lib)))))))

.DEFAULT_GOAL := all
.PHONY: all clean

all: $(STUB_OBJS)

clean:
	rm -rf $(GEN)
	rm -f $(STUB_OBJS)
