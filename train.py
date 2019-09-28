import FI_DataLoader
import torch.utils.data as data

def dataloader(img_file_path):
    datasets = FI_DataLoader.FI_Dataset(img_file_path)
    return data.DataLoader(datasets, batch_size=8, shuffle=True, num_workers=8)
def train():
    img_file_path = '../img'
    dataset = dataloader(img_file_path)
    dataset_size = len(dataset) * 8
    print('training images = %d' % dataset_size)


if __name__ == "__main__":
    train()