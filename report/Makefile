.PHONY: pdf watch check count clean

pdf:
	latexmk -pdf main.tex

watch:
	latexmk -pdf -pvc main.tex

check:
	chktex -q -n 1 -n 8 -n 13 -n 24 main.tex

count:
	@detex sections/*.tex frontmatter/abstract.tex frontmatter/tools-used.tex 2>/dev/null | wc -m

clean:
	latexmk -C main.tex
