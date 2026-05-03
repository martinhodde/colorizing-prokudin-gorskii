import os
import re
import skimage as sk
import skimage.io as skio

if __name__ == "__main__":
    # exclude the small images
    im_names = [f for f in os.listdir("out/") if re.search("^(?!(cathedral|monastery|tobolsk)).*.jpg$", f)]
    for im_name in im_names:
        img = skio.imread("out/" + im_name)
        img = sk.img_as_float(img)
        img = sk.transform.rescale(img, 0.75, multichannel=True, anti_aliasing=True)
        skio.imsave("downsampled/" + im_name, img)
