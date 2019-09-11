import torch.nn as nn
from network_architecture.ResidualBlocks import  InitialResEncoderBlock, ResidualBlock
from network_architecture.SpectralNormalization import SpectralNormalization
from network_architecture.AutoAttention import AutoAttention

class Discriminator(nn.Module):

    def __init__(self):
        super(Discriminator, self).__init__()

        self.activation_func = nn.LeakyReLU(0.1)

        self.discriminator_block0 = InitialResEncoderBlock(in_channels = 3, out_channels=32, activation_func=self.activation_func)

        self.encoder0 = ResidualBlock(in_channels=32, out_channels=64, hidden_channels=32, activation_func=self.activation_func, sample_type='down')
        self.encoder1 = ResidualBlock(in_channels=64, out_channels=128, hidden_channels=64, activation_func=self.activation_func, sample_type='down')

        self.attention_layer = AutoAttention(in_channels=128)
        self.encoder2 = ResidualBlock(in_channels=128, out_channels=128, hidden_channels=128, activation_func=self.activation_func, sample_type='down')
        self.encoder3 = ResidualBlock(in_channels=128, out_channels=128, hidden_channels=128, activation_func=self.activation_func, sample_type='down')

        self.discriminator_block1 = ResidualBlock(in_channels=128, out_channels=128, hidden_channels=128, activation_func=self.activation_func, sample_type='none')
        self.conv = SpectralNormalization(nn.Conv2d(128, 1, 3))

        self.encoders = [self.encoder0, self.encoder1, self.encoder2, self.encoder3]

    def forward(self, x):
        out = self.discriminator_block0(x)
        i = 0
        for encoder in self.encoders:
            if(i==2):
                out, attention = self.attention_layer(out)
            out = encoder(out)
            i+=1

        return self.conv(self.activation_func(self.discriminator_block1(out)))
