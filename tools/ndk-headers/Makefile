OUT ?= /var/tmp/ndk-headers/include
PY  ?= python3

.DEFAULT_GOAL := all
.PHONY: all clean

all:
	$(PY) $(CURDIR)/generate.py --output "$(OUT)"

clean:
	rm -rf "$(OUT)"
