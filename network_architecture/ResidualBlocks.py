import torch.nn as nn
import functools
from network_architecture.SpectralNormalization import SpectralNormalization

class InitialResEncoderBlock(nn.Module):

    def __init__(self, in_channels, out_channels, activation_func=nn.LeakyReLU()):
        super(InitialResEncoderBlock, self).__init__()

        self.conv_layer1 = SpectralNormalization(module=nn.Conv2d(in_channels, out_channels, kernel_size=3, stride=1, padding=1))
        self.conv_layer2 = SpectralNormalization(module=nn.Conv2d(out_channels, out_channels, kernel_size=3, stride=1, padding=1))
        self.bypass_layer = SpectralNormalization(module=nn.Conv2d(in_channels, out_channels, kernel_size=1, stride=1, padding=0))

        self.sequential = nn.Sequential(self.conv_layer1, activation_func, self.conv_layer2, nn.AvgPool2d(kernel_size=2, stride=2))
        self.shortcut_seq_layer = nn.Sequential(nn.AvgPool2d(kernel_size=2, stride=2), self.bypass_layer)

    def forward(self, img):
        return self.sequential(img) + self.shortcut_seq_layer(img)

class ResidualBlock(nn.Module):

    def __init__(self, in_channels, out_channels, hidden_channels=None, activation_func= nn.LeakyReLU(),
                 sample_type='none'):
        super(ResidualBlock, self).__init__()

        self.sample = True

        if sample_type == 'down':
            self.pool = nn.AvgPool2d(kernel_size=2, stride=2)
        elif sample_type == 'none':
            self.sample = False

        hidden_channels = out_channels if hidden_channels is None else hidden_channels

        self.conv_layer1 = SpectralNormalization(module=nn.Conv2d(in_channels, hidden_channels, kernel_size=3, stride=1, padding=1))
        self.conv_layer2 = SpectralNormalization(module=nn.Conv2d(hidden_channels, out_channels, kernel_size=3, stride=1, padding=1))
        self.bypass_layer = SpectralNormalization(module=nn.Conv2d(in_channels, out_channels, kernel_size=1, stride=1, padding=0))

        self.sequential = nn.Sequential(activation_func, self.conv_layer1, activation_func, self.conv_layer2, )
        self.shortcut_seq_layer = nn.Sequential(self.bypass_layer, )

    def forward(self, x):
        if self.sample:
            out = self.pool(self.sequential(x)) + self.pool(self.shortcut_seq_layer(x))
        else:
            out = self.sequential(x) + self.shortcut_seq_layer(x)

        return out

class ResidualBlockDecoder(nn.Module):
    def __init__(self, in_channels, out_channels, hidden_channels=None, activation_func=nn.LeakyReLU()):
        super(ResidualBlockDecoder, self).__init__()

        hidden_channels = out_channels if hidden_channels is None else hidden_channels
        norm_layer = functools.partial(nn.InstanceNorm2d, affine=True)

        self.conv_layer1 = SpectralNormalization(module=nn.Conv2d(in_channels, hidden_channels, kernel_size=3, stride=1, padding=1))
        self.conv_layer2 = SpectralNormalization(module=nn.ConvTranspose2d(hidden_channels, out_channels, kernel_size=3, stride=2, padding=1, output_padding=1))
        self.bypass_layer = SpectralNormalization(module=nn.ConvTranspose2d(in_channels, out_channels, kernel_size=3, stride=2, padding=1, output_padding=1))

        self.sequential = nn.Sequential(norm_layer(in_channels), activation_func, self.conv_layer1, norm_layer(hidden_channels), activation_func, self.conv_layer2, )
        self.shortcut_seq_layer = nn.Sequential(self.bypass_layer)

    def forward(self, x):
        return self.sequential(x) + self.shortcut_seq_layer(x)

class Output_Block(nn.Module):

    def __init__(self, in_channels, out_channels, kernel_size = 3, activation_func=nn.LeakyReLU()):
        super(Output_Block, self).__init__()

        self.conv_layer = SpectralNormalization(module=nn.Conv2d(in_channels, out_channels, kernel_size=3, padding=0, bias=True))
        self.sequential = nn.Sequential(activation_func, nn.ReflectionPad2d(int(kernel_size / 2)), self.conv_layer, nn.Tanh())

    def forward(self, x):
        return self.sequential(x)
