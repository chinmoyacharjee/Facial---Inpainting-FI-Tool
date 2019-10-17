import FI_DataLoader
import torch.utils.data as data
from Fi_model import FI

def dataloader(img_file_path):
    datasets = FI_DataLoader.FI_Dataset(img_file_path)
    return data.DataLoader(datasets, batch_size=8, shuffle=True, num_workers=8)
def train():
    img_file_path = '../img'
    dataset = dataloader(img_file_path)
    dataset_size = len(dataset) * 8

    model = FI(True)
    epoch = 0
    while(True):
        epoch += 1
        print('\n Training epoch: %d' % epoch)

        for i, data in enumerate(dataset):
            model.data(data)
            model.optimize_params_bias()
        model.update_learning_rate()

if __name__ == "__main__":
    train()