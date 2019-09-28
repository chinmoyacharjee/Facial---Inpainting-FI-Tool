import torch.utils.data as data
import os
from PIL import ImageFile, Image
import random
import task
import torchvision.transforms as transforms

class FI_Dataset(data.Dataset):
    def __init__(self, img_path_training):
        self.create_dataset(img_path_training)
        self.transformation()


    def __getitem__(self, item):
        img, img_path = self.load_img(item)
        mask = self.load_mask(img, item)
        return {'image':img, 'mask': mask, 'img_path': img_path}

    def __len__(self):
        return self.total_imgs

    def create_dataset(self, img_path_training):
        self.img_paths = []
        for root, _, file_names in os.walk(img_path_training):
            for file_name in sorted(file_names):
                if any(file_name.endswith(extension) for extension in [
                    '.jpg', '.JPG', '.jpeg', '.JPEG',
                    '.png', '.PNG', '.ppm', '.PPM', '.bmp', '.BMP',
                ]):
                    path = os.path.join(root, file_name)
                    self. img_paths.append(path)
        self.total_imgs = len(self.img_paths)

    def load_img(self, index):
        ImageFile.LOAD_TRUNCATED_IMAGES = True
        img_path = self.img_paths[index % self.total_imgs]
        img_pil = Image.open(img_path).convert('RGB')
        img_truth = self.transform(img_pil)
        img_pil.close()
        return img_truth, img_path

    def load_mask(self, img_truth, index):
        return task.random_regular_mask(img_truth) \
            if random.randint(0, 1) == 0 else task.random_irregular_mask(img_truth)

    def transformation(self):
        tl = []
        tl.append(transforms.Resize([266, 266]))
        tl.append(transforms.RandomCrop([256, 256]))
        tl += [transforms.ToTensor()]
        self.transform = transforms.Compose(tl)


