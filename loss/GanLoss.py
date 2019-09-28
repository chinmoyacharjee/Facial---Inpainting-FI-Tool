import torch
from torch import nn


class GANLoss(nn.Module):

    def __init__(self, target_real_label=1.0, target_fake_label=0.0):

        super(GANLoss, self).__init__()
        self.register_buffer('real_label', torch.tensor(target_real_label))
        self.register_buffer('fake_label', torch.tensor(target_fake_label))
        self.loss = nn.MSELoss()


    def __call__(self, prediction, target_is_real, is_disc=False):
        labels = (self.real_label if target_is_real else self.fake_label).expand_as(prediction).type_as(prediction)
        loss = self.loss(prediction, labels)
        return loss
