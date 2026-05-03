# Colorizing Prokudin-Gorskii

Reconstructs full-color images from the
[Prokudin-Gorskii](https://en.wikipedia.org/wiki/Sergey_Prokudin-Gorsky)
glass-plate negatives, which captured each scene as three filtered monochrome
exposures. Aligns the three channels via an
[image-pyramid](https://en.wikipedia.org/wiki/Pyramid_%28image_processing%29)
search and composites them into RGB. Optional auto white balance, contrast
adjustment, and
[Canny edge detection](https://en.wikipedia.org/wiki/Canny_edge_detector).

Full writeup: [martinhodde.com/projects/colorizing-prokudin-gorskii](https://martinhodde.com/projects/colorizing-prokudin-gorskii/)

## Setup

```
pip install -r requirements.txt
```

The TIFF glass-plate scans are quite large, so they have been ommitted from this repo. Download the originals from the
[Library of Congress collection](https://www.loc.gov/collections/prokudin-gorskii/about-this-collection/)
and place them under `data/`.

## Run

```
python main.py [-h] [-w] [-c] [-e] [filename]
```

By default, colorizes every image in `data/` and writes the results to
`out/`. Pass a single filename to process just that image. Each flag adds
one of the optional post-processing steps from the writeup:

- `-w` auto white balance (*White Balancing*)
- `-c` contrast adjustment (*Contrasting*)
- `-e` Canny edge detection (*Edge Detection*)

Example:

```
python main.py -w -c -e
```
