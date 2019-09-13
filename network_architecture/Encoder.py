import torch.nn.functional as F
import torch.nn as nn
import torch
from network_architecture.ResidualBlocks import InitialResEncoderBlock, ResidualBlock

class Encoder(nn.Module):

    def __init__(self):
        super(Encoder, self).__init__()

        self.layers = 5
        self.z_nc = 128
        self.L = 6

        self.res_block_encoder0 = InitialResEncoderBlock(in_channels=3, out_channels=32, activation_func=nn.LeakyReLU(negative_slope=0.1))

        self.res_block0 = ResidualBlock(in_channels=32, out_channels=64, hidden_channels=32, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='down')
        self.res_block1 = ResidualBlock(in_channels=64, out_channels=128, hidden_channels=64, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='down')
        self.res_block2 = ResidualBlock(in_channels=128, out_channels= 128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='down')
        self.res_block3 = ResidualBlock(in_channels=128, out_channels=128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='down')

        self.res_blocks = [self.res_block0, self.res_block1, self.res_block2, self.res_block3]

        self.infer_prior_blocks = []
        for i in range(self.L):
            inf_block = ResidualBlock(in_channels=128, out_channels=128, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='none')
            setattr(self, 'infBlock' + str(i), inf_block)

            self.infer_prior_blocks.append(inf_block)

        self.posterior = ResidualBlock(in_channels=128, out_channels=256, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='none')
        self.prior = ResidualBlock(in_channels=128, out_channels=256, hidden_channels=128, activation_func=nn.LeakyReLU(negative_slope=0.1), sample_type='none')


    def forward(self, img_with_mask, img_mask_compliment = None):

        img = torch.cat([img_with_mask, img_mask_compliment], dim=0)\
            if type(img_mask_compliment) != type(None) else img_with_mask

        out = self.res_block_encoder0(img)
        feature = [out]
        for res_blk in self.res_blocks:
            out = res_blk(out)
            feature.append(out)

        distributions = []
        p_mu = None
        p_std = None
        q_mu = None
        q_std = None

        two_path = True if type(img_mask_compliment) != type(None) else False
        print("two_path", two_path)
        # two path
        if two_path:
            f_m, f_c = out.chunk(2)
            o = self.posterior(f_c)
            p_mu, p_std = torch.split(o, self.z_nc, dim=1)
        else:
            f_m = out
            for inf_block in self.infer_prior_blocks:
                f_m = inf_block(f_m)

            # get distribution
            o = self.prior(f_m)
            q_mu, q_std = torch.split(o, self.z_nc, dim=1)

        if two_path:
            distributions.append([p_mu, F.softplus(p_std), q_mu, F.softplus(q_std)])
            return  distributions, feature
        else:
            distributions.append([q_mu, F.softplus(q_std)])
            return distributions, feature