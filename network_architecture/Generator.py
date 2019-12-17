import torch.nn as nn
import torch
from network_architecture.ResidualBlocks import  ResidualBlock, ResidualBlockDecoder, Output_Block
from network_architecture.AutoAttention import AutoAttention
class Generator(nn.Module):

    def __init__(self):

        super(Generator, self).__init__()
        self.layers = 5

        # this networks depends on it
        self.output_scale = 4

        self.generator = ResidualBlock(in_channels=128, out_channels=128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='none')

        self.decoder0 = ResidualBlockDecoder(in_channels=128, out_channels=128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1))

        self.decoder1 = ResidualBlockDecoder(in_channels=128, out_channels=128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1))
        self.out1 = Output_Block(in_channels=128, out_channels=3, kernel_size=3, activation_func=nn.LeakyReLU(negative_slope=0.1))
        self.attention_layer = AutoAttention(in_channels=128)

        self.decoder2 = ResidualBlockDecoder(in_channels=131, out_channels=128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1))
        self.out2 = Output_Block(in_channels=128, out_channels=3, kernel_size=3, activation_func=nn.LeakyReLU(negative_slope=0.1))

        self.decoder3 = ResidualBlockDecoder(in_channels=131, out_channels=64, hidden_channels=64, activation_func=nn.LeakyReLU(negative_slope=0.1))
        self.out3 = Output_Block(in_channels=64, out_channels=3, kernel_size=3, activation_func=nn.LeakyReLU(negative_slope=0.1))

        self.decoder4 = ResidualBlockDecoder(in_channels=67, out_channels=32, hidden_channels=32, activation_func=nn.LeakyReLU(negative_slope=0.1))
        self.out4 = Output_Block(in_channels=32, out_channels=3, kernel_size=3, activation_func=nn.LeakyReLU(negative_slope=0.1))

        self.decoder_blocks_1_4 = [self.decoder1, self.decoder2, self.decoder3, self.decoder4]
        self.output_1_4 = [self.out1, self.out2, self.out3, self.out4]


    def forward(self, z, f_m=None, f_e=None, mask=None):

        f = self.generator(z)
        # the features come from mask regions and valid regions, we directly add them together
        out = f_m + f
        results= []
        attention = 0

        out = self.decoder0(out)

        i = 1
        for decoder_block in self.decoder_blocks_1_4:
            out = decoder_block(out)
            if(i==1):
                out, attention = self.attention_layer(out, f_e, mask)
            output = self.output_1_4[i-1](out)
            results.append(output)
            out = torch.cat([out, output], dim=1)
            i += 1

        # for i in range(len(self.decoder_blocks_1_4)):
        #     out = self.decoder_blocks_1_4[i](out)
        #     if(i==1):
        #         out, attention = self.attention_layer(out, f_e, mask)
        #     output = self.output_1_4[i](out)
        #     results.append(output)
        #     out = torch.cat([out, output], dim=1)


        return results, attention