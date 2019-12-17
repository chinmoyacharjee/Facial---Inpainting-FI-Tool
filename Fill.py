from io import BytesIO, StringIO

from Fi_model import FI
from PIL import Image, ImageQt
import random, io, os
import numpy as np
import torch
import torchvision.transforms as transforms
import matplotlib.pyplot as plt
import task
import cv2
import base64
import util

transform = transforms.Compose([
    transforms.Scale((256, 256)),
    transforms.ToTensor()])

transform2 = transforms.Compose([
    transforms.Scale((1024, 1024)),
    transforms.ToTensor()])

transform3 = transforms.Compose([
        transforms.ToTensor()])



def tensor2im(image_tensor, bytes=255.0, imtype=np.uint8):
    if image_tensor.dim() == 3:
        image_numpy = image_tensor.cpu().float().numpy()
    else:
        image_numpy = image_tensor[0].cpu().float().numpy()
    image_numpy = (np.transpose(image_numpy, (1, 2, 0)) + 1) / 2.0 * bytes

    return image_numpy.astype(imtype)

def init_model():
    fi = FI(False)
    return  fi


def transform_truth_image(img_data):
    imgdata = base64.b64decode(img_data)

    img_truth_file_name = util.random_file_name()
    img_truth_file_path = "../temp/" + img_truth_file_name
    with open(img_truth_file_path, 'wb') as f:
        f.write(imgdata)

    img_truth = cv2.imread(img_truth_file_path)
    img_truth = cv2.cvtColor(img_truth, cv2.COLOR_BGR2RGB)
    img_truth = cv2.resize(img_truth, (256, 256), interpolation=cv2.INTER_LINEAR)
    img_truth = Image.fromarray(img_truth)
    img_truth = transform3(img_truth)
    img_truth = img_truth.unsqueeze(0).cuda(0, async=True)
    img_truth = img_truth * 2 - 1

    Image.fromarray(tensor2im(img_truth), 'RGB').save(img_truth_file_path)
    with open(img_truth_file_path, "rb") as image_file:
        encoded_string = base64.b64encode(image_file.read())
    return encoded_string, img_truth_file_path

def create_input_for_filling(img_truth_file_path, mask_file_path):
    pil_im = Image.open(mask_file_path)
    # transform the image to the tensor
    img_truth = cv2.imread(img_truth_file_path)
    img_truth = cv2.cvtColor(img_truth, cv2.COLOR_BGR2RGB)
    # img_truth = cv2.resize(img_truth, (256, 256), interpolation=cv2.INTER_LINEAR)
    img_truth = Image.fromarray(img_truth)
    img = transform3(img_truth)
    print(img.size())
    # img.resize_(3, 256, 256)

    mask = torch.autograd.Variable(transform(pil_im).resize_(3, 256, 256)).unsqueeze(0)

    print(mask.size())

    mask = (mask < 1).float()

    img = img.unsqueeze(0).cuda(0, async=True)
    mask = mask.cuda(0, async=True)

    mask = mask
    img_truth = img * 2 - 1
    img_m = mask * img_truth
    img_c = (1 - mask) * img_truth

    return img_m, img_c, img_truth, mask

def high_resoluted():
    pil_im = Image.open('./inputs/mask.png')
    # transform the image to the tensor
    img_truth = Image.open('./inputs/img_truth.png')
    img = transform3(img_truth)
    mask = torch.autograd.Variable(transform2(pil_im).resize_(1, 3, 1024, 1024))
    img = img.unsqueeze(0).cuda(0, async=True)
    mask = mask.cuda(0, async=True)

    # get I_m and I_c for image with mask and complement regions for training
    # mask = 1 - mask
    print(mask.size(), img.size())
    mask = 1 - mask
    img_truth = img * 2 - 1
    img_m = mask * img_truth
    Image.fromarray(tensor2im(img_m)).save("img_m_temp22.png")


    img_c = (1 - mask) * img_truth

    img_g = cv2.imread("img_g.png")

    # You may need to convert the color.
    # img_g = cv2.cvtColor(img_g, cv2.COLOR_BGR2RGB)
    # img_g =cv2.resize(img_g,(1024,1024), interpolation=cv2.INTER_LINEAR)
    # img_g = Image.fromarray(img_g)

    img_g = Image.open('img_g.png')
    img_g = transform2(img_g).cuda(0, async=True)
    Image.fromarray(tensor2im(img_g), 'RGB').save("img_g4.png")

    img_out2 = (1 - mask) * img_g + mask * img_m
    #
    Image.fromarray(tensor2im(img_out2), 'RGB').save("final2.png")


def fill(img_truth_file_path, mask_file_path, final_file_path):
    model = init_model()
    img_m, img_c, img_truth, mask = create_input_for_filling(img_truth_file_path, mask_file_path)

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
        img_out = (1 - mask) * img_g[-1].detach().cuda() + mask * img_m

        Image.fromarray(tensor2im(img_g[-1].detach().cuda()), 'RGB').save("img_g4.png")

        Image.fromarray(tensor2im(img_out), 'RGB').save(final_file_path)

        score = model.discriminator(img_out).mean()
        print(score)

        with open(final_file_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read())
        return encoded_string




def init_fill():
    pass
    # fill()
    # init_model()

