# Copyright (c) 2026 Faris Muhammad
# SPDX-License-Identifier: MIT

LMP     ?= lmp
PYTHON  ?= python3
DATA    := data

# Any size works (make 250mb, make 5gb); python3 sizes.py 5gb --describe says what it builds.
# The original three:
#
# name    cells  frames  every    atoms      size     LAMMPS time (1 core)
# 10mb      10     40     100      4,000     ~10 MB     ~15 s
# 100mb     20     50      50     32,000    ~100 MB     ~1 min
# 1gb       40     62      20    256,000      ~1 GB     ~5 min

all: 10mb 50mb 100mb 500mb 1gb

%kb: $(DATA)/melt_%kb.lammpstrj ;
%mb: $(DATA)/melt_%mb.lammpstrj ;
%gb: $(DATA)/melt_%gb.lammpstrj ;
%tb: $(DATA)/melt_%tb.lammpstrj ;

# Renamed from .part only when LAMMPS finishes
$(DATA)/melt_%.lammpstrj: in.melt
	@mkdir -p $(DATA)
	@$(PYTHON) sizes.py $* --describe
	$(LMP) -in in.melt -screen none -log $(basename $@).log \
		$(shell $(PYTHON) sizes.py $*) -var file $@.part
	mv $@.part $@

.PHONY: all
.PRECIOUS: $(DATA)/melt_%.lammpstrj
