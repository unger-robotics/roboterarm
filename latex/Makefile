# AMR-Dashboard Farbdesign-Blatt — XeLaTeX-Build
# Nutzung:  make        -> PDF in latex/ bauen und eine Kopie nach ../ (Repo-Stamm) legen
#           make clean  -> Hilfsdateien entfernen

TEX  := xelatex
JOB  := AMR-Dashboard-Farbdesign
FLAGS:= -interaction=nonstopmode -halt-on-error
OUT  := ../$(JOB).pdf

.PHONY: all clean distclean

all: $(OUT)

$(OUT): $(JOB).pdf
	cp -f $(JOB).pdf $(OUT)
	@echo ">> $(OUT)"

$(JOB).pdf: $(JOB).tex $(wildcard fonts/*.ttf)
	$(TEX) $(FLAGS) $(JOB).tex >/dev/null
	$(TEX) $(FLAGS) $(JOB).tex >/dev/null

clean:
	rm -f $(JOB).aux $(JOB).log $(JOB).out

distclean: clean
	rm -f $(JOB).pdf
