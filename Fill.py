from Fi_model import FI
from PIL import Image, ImageQt
import random, io, os
import numpy as np
import torch
import torchvision.transforms as transforms
import matplotlib.pyplot as plt
import task
transform = transforms.Compose([transforms.ToTensor()])

def tensor2im(image_tensor, bytes=255.0, imtype=np.uint8):
    if image_tensor.dim() == 3:
        image_numpy = image_tensor.cpu().float().numpy()
    else:
        image_numpy = image_tensor[0].cpu().float().numpy()
    image_numpy = (np.transpose(image_numpy, (1, 2, 0)) + 1) / 2.0 * bytes

    return image_numpy.astype(imtype)

def init_model():
    fi = FI()
    return  fi

def create_input_for_filling():
    pil_im = Image.open('./inputs/mask.png')
    # transform the image to the tensor
    img_truth = Image.open('./inputs/img_truth.png')
    img = transform(img_truth)

    mask = torch.autograd.Variable(transform(pil_im)).unsqueeze(0)
    mask = (mask < 1).float()

    img = img.unsqueeze(0).cuda(0, async=True)
    mask = mask.cuda(0, async=True)

    # get I_m and I_c for image with mask and complement regions for training
    mask = 1 - mask
    img_truth = img * 2 - 1
    img_m = mask * img_truth
    img_c = (1 - mask) * img_truth

    return img_m, img_c, img_truth, mask

def fill():
    model = init_model()
    img_m, img_c, img_truth, mask = create_input_for_filling()

    Image.fromarray(tensor2im(img_m)).save("img_m_temp.png")
    Image.fromarray(tensor2im(img_c), 'RGB').save("img_c_temp.png")
    Image.fromarray(tensor2im(img_truth), 'RGB').save("img_truth_temp.png")
    Image.fromarray(tensor2im(mask)).save("mask_temp.png")

    with torch.no_grad():
        # encoder process
        distributions, f = model.encoder(img_m)
        q_distribution = torch.distributions.Normal(distributions[-1][0], distributions[-1][1])

        z = q_distribution.sample()

        # decoder process
        scale_mask = task.scale_pyramid(mask, 4)

        img_g, _ = model.generator(z, f_m=f[-1], f_e=f[2], mask=scale_mask[0].chunk(3, dim=1)[0])
        Image.fromarray(tensor2im(img_g[-1]), 'RGB').save("img_g.png")
        img_out = (1 - mask) * img_g[-1].detach() + mask * img_m
        Image.fromarray(tensor2im(img_out), 'RGB').save("final.png")
        # get score
        score = model.discriminator(img_out).mean()
        print(score)



def init_fill():
    fill()
    # init_model()

