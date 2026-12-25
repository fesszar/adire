SOURCES=$(shell sed -n 's/^  - //p' sources/config.yaml | sed 's|^|sources/|')
FAMILY=$(shell sed -n 's/^familyName: //p' sources/config.yaml)

help:
	@echo "###"
	@echo "# Build targets for $(FAMILY)"
	@echo "###"
	@echo
	@echo "  make build:  Builds the fonts from the UFO sources and places them in the fonts/ directory"
	@echo "  make draw:   Draws the fonts again from the Python scripts in scripts/irawo/"
	@echo "  make test:   Tests the fonts with fontspector, and stops on any FAIL"
	@echo "  make proof:  Creates HTML proof documents in the out/proof/ directory"
	@echo

build: build.stamp

venv: venv/touchfile

build.stamp: venv sources/config.yaml $(SOURCES)
	rm -rf fonts
	(for config in sources/config*.yaml; do . venv/bin/activate; gftools builder $$config; done) && touch build.stamp

draw: venv
	. venv/bin/activate; python3 scripts/irawo/build.py --family adire --version 1.000 --out fonts/ttf

venv/touchfile: requirements.txt
	test -d venv || python3 -m venv venv
	. venv/bin/activate; pip install -Ur requirements.txt
	touch venv/touchfile

# googlefonts/repo/dirname_matches_nameid_1 is skipped because it checks the ofl/adire/ folder of the
# google/fonts repository. The fonts here are in fonts/ttf/, so it can't pass in this repository.
# It passes once the fonts are copied into ofl/adire/.
FONTSPECTOR_SKIP=googlefonts/repo/dirname_matches_nameid_1

test: build.stamp
	which fontspector || (echo "fontspector not found. Please install it with 'cargo binstall fontspector'." && exit 1)
	TOCHECK=$$(find fonts/ttf -type f 2>/dev/null); mkdir -p out/ out/fontspector; fontspector --profile googlefonts -x $(FONTSPECTOR_SKIP) -e fail -l warn --full-lists --succinct --html out/fontspector/fontspector-report.html --ghmarkdown out/fontspector/fontspector-report.md --badges out/badges $$TOCHECK || (echo '::error file=sources/config.yaml,title=fontspector failures::fontspector reported a FAIL. The report is in out/fontspector/.' && exit 1)

proof: venv build.stamp
	which diff3proof || (echo "diff3proof not found. Please install it with 'cargo binstall diffenator3'." && exit 1)
	TOCHECK=$$(find fonts/ttf -type f 2>/dev/null); . venv/bin/activate; mkdir -p out/ out/proof; diff3proof $$TOCHECK --output out/proof

clean:
	rm -rf venv build.stamp out
	find . -name "*.pyc" -delete

update: venv
	venv/bin/pip install --upgrade pip-tools
	venv/bin/pip-compile --upgrade --verbose --resolver=backtracking requirements.in
	venv/bin/pip-sync requirements.txt
	git commit -m "Update requirements" requirements.txt
	git push

.PHONY: help build venv draw test proof clean update
