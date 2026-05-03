import glob
import argparse

import numpy as np
import skimage as sk
import skimage.io as skio

def colorize(imname, w_balance, contrast, e_detection, write_disp):
    # read in the image
    im = skio.imread(imname)

    # convert to double 
    im = sk.img_as_float(im)

    # compute the height of each part (just 1/3 of total)
    height = np.floor(im.shape[0] / 3.0).astype(int)

    # separate color channels
    b = im[:height]
    g = im[height : 2 * height]
    r = im[2 * height : 3 * height]

    b_feat, g_feat, r_feat, = b, g, r
    ed_str = ""
    if e_detection:
        # apply edge detector filter to featurize channels
        b_feat = edge_detector(b)
        g_feat = edge_detector(g)
        r_feat = edge_detector(r)
        ed_str = "_ed"

    # compute optimal displacements via image pyramid search algorithm
    # [-15, 15] coarse range, [-8, 8] fine range
    g_dx, g_dy = pyramid(g_feat, b_feat)
    r_dx, r_dy = pyramid(r_feat, b_feat)

    # align the images
    ag = align(g, g_dx, g_dy)
    ar = align(r, r_dx, r_dy)

    # crop the images by 5% on each side to eliminate some of the artifacts
    cropped_channels = [crop(c, 0.05) for c in [ar, ag, b]]

    # create a color image
    im_out = np.dstack(cropped_channels)

    # apply auto white-balancing
    wb_str = ""
    if w_balance:
        im_out = white_balance(im_out)
        wb_str = "_wb"
        
    # apply auto contrasting
    c_str = ""
    if contrast:
        im_out = adjust_contrast(im_out)
        c_str = "_c"
        
    # save the image
    fname = 'out/{}_colorized{}{}{}.jpg'.format(imname[5 : -4], wb_str, c_str, ed_str)
    skio.imsave(fname, sk.img_as_ubyte(np.clip(im_out, 0, 1)))

    # record best displacements
    if write_disp:
        f = open("displacements.txt", "a")
        f.write("Red displacement for {}: ({}, {})\n".format(imname, r_dx, r_dy))
        f.write("Green displacement for {}: ({}, {})\n".format(imname, g_dx, g_dy))
        f.close()

def edge_detector(img):
    # convolution with Sobel filter
    return sk.filters.sobel(img)

def white_balance(img):
    # white balancing using gray-world assumption
    return (img * (img.mean() / img.mean(axis=(0, 1)))).clip(0, 1)

def adjust_contrast(img):
    # contrast limited adaptive histogram equalization
    return sk.exposure.equalize_adapthist(img, clip_limit=0.005)

def pyramid(c1, c2, d_coarse=15, d_fine=8, size_thresh=512):
    if max(c1.shape) < size_thresh:
        # image is small enough to run exhaustive search
        return displacement(c1, c2, d_coarse)
    else:
        c1_r, c2_r = sk.transform.rescale(c1, 0.5, anti_aliasing=True), sk.transform.rescale(c2, 0.5, anti_aliasing=True)
        dx, dy = tuple(2 * disp for disp in pyramid(c1_r, c2_r, d_coarse, d_fine))

        # refine displacement over smaller range
        return tuple(sum(x) for x in zip((dx, dy), displacement(align(c1, dx, dy), c2, d_fine)))

def displacement(c1, c2, d):
    # crop channels by 20% on each side to help with metric accuracy
    cropped_c2 = crop(c2, 0.2)

    best_ncc = -float("inf")
    best_x, best_y = 0, 0
    for x in range(-d, d + 1):
        for y in range(-d, d + 1):
            cropped_c1 = crop(align(c1, x, y), 0.2)
            ncc = norm_cross_corr(cropped_c1, cropped_c2)

            # update displacement values if NCC improves
            if ncc > best_ncc:
                best_ncc = ncc
                best_x, best_y = x, y

    return best_x, best_y

def align(c, dx, dy):
    # roll image channel by dx, dy
    return np.roll(c, (dy, dx), axis=(0, 1))

def crop(im, p):
    # crop image channel by proportion p on each side
    s0, s1 = round(im.shape[0] * p), round(im.shape[1] * p)
    return im[s0 : -s0, s1 : -s1]

def norm_cross_corr(c1, c2):
    # compute the NCC on the two flattened image channels
    c1, c2 = c1.flatten(), c2.flatten()
    return (c1 / np.linalg.norm(c1)) @ (c2 / np.linalg.norm(c2))

if __name__ == "__main__":
    # parse command-line arguments
    parser = argparse.ArgumentParser(description="Colorize image(s).")
    parser.add_argument("image_path", type=str, nargs='?', help="Optional image path.")
    parser.add_argument("-w", action="store_true", help="Apply automatic white balancing.")
    parser.add_argument("-c", action="store_true", help="Apply automatic contrasting.")
    parser.add_argument("-e", action="store_true", help="Apply edge detection alignment.")
    parser.add_argument("-d", action="store_true", help="Write red and green channel displacements to .txt file.")
    args = parser.parse_args()

    if args.image_path:
        colorize("data/" + args.image_path, args.w, args.c, args.e, args.d)
    else:
        im_paths = glob.glob("data/*")
        for im_path in im_paths:
            colorize(im_path, args.w, args.c, args.e, args.d)
