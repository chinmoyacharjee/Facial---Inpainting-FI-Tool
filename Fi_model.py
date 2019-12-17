
from network_architecture.init_net import *
from torch import nn
from loss.GanLoss import GANLoss
import itertools
import task
from torch.optim import lr_scheduler

"""
lambda_g: 1.0
lambda_kl: 20.0
lambda_rec: 20.0
loadSize: [266, 266]
lr: 0.0001
"""
import os
import torch
import sys
class FI():
    def __init__(self, is_train):
        self.pths = ['encoder' , 'generator', 'discriminator', 'discriminator_rec']
        self.pth_dir = "/models/"

        self.encoder = create_encoder(gpu_ids=[0])
        self.generator = create_generator(gpu_ids=[0])
        self.discriminator = create_dicriminator(gpu_ids=[0])
        self.discriminator_rec = create_dicriminator(gpu_ids=[0])
        if is_train:
            self.L1loss = torch.nn.L1Loss()
            self.L2loss = torch.nn.MSELoss()
            self.GANloss = GANLoss()
            self.opt_generator = torch.optim.Adam(
                itertools.chain(filter(lambda p: p.requires_grad, self.generator.parameters()),
                                (lambda p: p.requires_grad, self.encoder.parameters())), lr=0.0001, betas=(0.0, 0.999))
            self.opt_discriminator = torch.optim.Adam(
                itertools.chain(filter(lambda p: p.requires_grad, self.discriminator.parameters()),
                                filter(lambda p: p.requires_grad, self.discriminator_rec.parameters())), lr=0.0001, betas=(0.0, 0.999))
            self.optimizers = [self.opt_generator, self.opt_discriminator]

            self.schedule()

        self.load_models()


    def check_value(self):
        # new_path = './models/' + self.pths[0] + '.pth'
        # prev_path = './models/FI_net_' + self.pths[0] + '.pth'
        # model_new = torch.load(new_path)
        # model_prev = torch.load(prev_path)
        # prev_values = []
        # for key, value in model_prev.items():
        #     prev_values.append(value)
        #
        # new_values = []
        # for key, value in model_new.items():
        #     new_values.append(value)

        # print(new_values[0])
        # print(prev_values[0])
        self.loss_names = ['kl_rec', 'kl_g', 'app_rec', 'app_g', 'ad_g', 'img_d', 'ad_rec', 'img_d_rec']

        self.gpu_ids = [0]
        self.output_scale = 4

        self.encoder = create_encoder(gpu_ids=[0])
        self.generator = create_generator(gpu_ids=[0])
        self.discriminator = create_dicriminator(gpu_ids=[0])
        self.discriminator_rec = create_dicriminator(gpu_ids=[0])

        # self.optimizers = []


    def schedule(self):
        def lambda_rule(epoch):
            lr_l = 1.0 - max(0, epoch + 1 + 1 + 1 - 5000000) / float(0 + 1)
            return lr_l
        self.schedulers = [lr_scheduler.LambdaLR(optimizer, lr_lambda=lambda_rule) for optimizer in self.optimizers]

    def data(self, input):

        self.input = input
        self.image = self.input['img']
        self.mask = self.input['mask']

        if len(self.gpu_ids) > 0:
            self.image = self.image.cuda(self.gpu_ids[0], async=True)
            self.mask = self.mask.cuda(self.gpu_ids[0], async=True)

        # get I_m and I_c for image with mask and complement regions for training
        self.img_truth = self.image * 2 - 1
        self.img_with_mask = self.mask * self.img_truth
        self.img_mask_compliment = (1 - self.mask) * self.img_truth

        # get multiple scales image ground truth and mask for training
        self.scale_image = task.scale_pyramid(self.img_truth, self.output_scale)
        self.scale_mask = task.scale_pyramid(self.mask, self.output_scale)


        for it in self.pths:

            new_path = './models/' + it + '.pth'
            prev_path = './models/FI_net_' + it + '.pth'

            model_new = torch.load(new_path)
            model_prev = torch.load(prev_path)

            prev_values = []
            for key, value in model_prev.items():
                prev_values.append(value)

            new_values = []
            for key, value in model_new.items():
                new_values.append(value)

            for i in range(len(new_values)):
                print(torch.equal(new_values[i], prev_values[i]))




    def save_dict(self):

        torch.save(self.encoder.state_dict(), './models/encoder.pth')
        torch.save(self.generator.state_dict(), './models/generator.pth')
        torch.save(self.discriminator.state_dict(), './models/discriminator.pth')
        torch.save(self.discriminator_rec.state_dict(), './models/discriminator_rec.pth')

        for it in self.pths:

            new_path = './models/' + it + '.pth'
            prev_path = './models/FI_net_' + it + '.pth'

            model_new = torch.load(new_path)
            model_prev = torch.load(prev_path)

            values = []
            for key, value in model_prev.items():
                values.append(value)

            i = 0
            for key, _ in model_new.items():
                model_new[key] = values[i]
                i += 1

            torch.save(model_new, new_path)

        # values = []
        # for key, _ in encoder_prev.items():
        #     prev_k_list.append(key)
        #
        # for key, _ in encoder_new.items():
        #     new_k_list.append(key)
        #
        # print(len(new_k_list), len(prev_k_list))
        #
        # for i in range(len(new_k_list)):
        #     print("{} --- {}".format(new_k_list[i], prev_k_list[i]))
    def get_encoder_distribution(self, distributions):
        """Calculate encoder distribution for img_m, img_c"""
        # get distribution
        sum_valid = (torch.mean(self.mask.view(self.mask.size(0), -1), dim=1) - 1e-5).view(-1, 1, 1, 1)

        m_sigma = 1 / (1 + ((sum_valid - 0.8) * 8).exp_())
        p_distribution, q_distribution, kl_rec, kl_g = 0, 0, 0, 0
        self.distribution = []
        for distribution in distributions:
            p_mu, p_sigma, q_mu, q_sigma = distribution
            # the assumption distribution for different mask regions
            m_distribution = torch.distributions.Normal(torch.zeros_like(p_mu), m_sigma * torch.ones_like(p_sigma))
            # m_distribution = torch.distributions.Normal(torch.zeros_like(p_mu), torch.ones_like(p_sigma))
            # the post distribution from mask regions
            p_distribution = torch.distributions.Normal(p_mu, p_sigma)
            p_distribution_fix = torch.distributions.Normal(p_mu.detach(), p_sigma.detach())
            # the prior distribution from valid region
            q_distribution = torch.distributions.Normal(q_mu, q_sigma)

            # kl divergence
            kl_rec += torch.distributions.kl_divergence(m_distribution, p_distribution)

            kl_g += torch.distributions.kl_divergence(p_distribution_fix, q_distribution)

            self.distribution.append([torch.zeros_like(p_mu), m_sigma * torch.ones_like(p_sigma), p_mu, p_sigma, q_mu, q_sigma])

        return p_distribution, q_distribution, kl_rec, kl_g

    def get_generator_data(self, p_distribution, q_distribution, f):
        """Process the encoder feature and distributions for generation network"""
        f_m = torch.cat([f[-1].chunk(2)[0], f[-1].chunk(2)[0]], dim=0)
        f_e = torch.cat([f[2].chunk(2)[0], f[2].chunk(2)[0]], dim=0)
        scale_mask = task.scale_img(self.mask, size=[f_e.size(2), f_e.size(3)])
        mask = torch.cat([scale_mask.chunk(3, dim=1)[0], scale_mask.chunk(3, dim=1)[0]], dim=0)
        z_p = p_distribution.rsample()
        z_q = q_distribution.rsample()
        z = torch.cat([z_p, z_q], dim=0)
        return z, f_m, f_e, mask

    def forward(self):
        distributions, f = self.encoder(self.img_with_mask, self.img_mask_compliment)
        p_distribution, q_distribution, self.kl_rec, self.kl_g = self.get_encoder_distribution(distributions)

        # decoder process
        z, f_m, f_e, mask = self.get_generator_data(p_distribution, q_distribution, f)
        results, attn = self.generator(z, f_m, f_e, mask)
        self.img_rec = []
        self.img_g = []
        for result in results:
            img_rec, img_g = result.chunk(2)
            self.img_rec.append(img_rec)
            self.img_g.append(img_g)
        self.img_out = (1 - self.mask) * self.img_g[-1].detach() + self.mask * self.img_truth

    def backward_D_basic(self, netD, real, fake):
        """Calculate GAN loss for the discriminator"""
        # Real
        D_real = netD(real)
        D_real_loss = self.GANloss(D_real, True, True)
        # fake
        D_fake = netD(fake.detach())
        D_fake_loss = self.GANloss(D_fake, False, True)
        # loss for discriminator
        D_loss = (D_real_loss + D_fake_loss) * 0.5

        D_loss.backward()

        return D_loss

    def _freeze(*args):
        """freeze the network for forward process"""
        for module in args:
            if module:
                for p in module.parameters():
                    p.requires_grad = False

    def _unfreeze(*args):
        """ unfreeze the network for parameter update"""
        for module in args:
            if module:
                for p in module.parameters():
                    p.requires_grad = True

    def backward_D(self):
        """Calculate the GAN loss for the discriminators"""
        self._unfreeze(self.discriminator, self.discriminator)
        self.loss_img_d = self.backward_D_basic(self.discriminator, self.img_truth, self.img_g[-1])
        self.loss_img_d_rec = self.backward_D_basic(self.discriminator_rec, self.img_truth, self.img_rec[-1])

    def backward_G(self):
        """Calculate training loss for the generator"""

        # encoder kl loss
        self.loss_kl_rec = self.kl_rec.mean() * 20.0 * 4
        self.loss_kl_g = self.kl_g.mean() * 20.0 * 4

        # generator adversarial loss
        self._freeze(self.discriminator, self.discriminator_rec)
        # g loss fake
        D_fake = self.discriminator(self.img_g[-1])
        self.loss_ad_g = self.GANloss(D_fake, True, False) * 1.0

        # rec loss fake
        D_fake = self.discriminator_rec(self.img_rec[-1])
        D_real = self.discriminator_rec(self.img_truth)
        self.loss_ad_rec = self.L2loss(D_fake, D_real) * 1.0

        # calculate l1 loss ofr multi-scale outputs
        loss_app_rec, loss_app_g = 0, 0
        for i, (img_rec_i, img_fake_i, img_real_i, mask_i) in enumerate(zip(self.img_rec, self.img_g, self.scale_image, self.scale_mask)):
            loss_app_rec += self.L1loss(img_rec_i, img_real_i)

            loss_app_g += self.L1loss(img_fake_i*mask_i, img_real_i*mask_i)
        self.loss_app_rec = loss_app_rec * 20.0
        self.loss_app_g = loss_app_g * 20.0

        total_loss = 0

        for name in self.loss_names:
            if name != 'img_d' and name != 'img_d_rec':
                total_loss += getattr(self, "loss_" + name)

        total_loss.backward()


    def optimize_params_bias(self):
        self.forward()
        self.opt_discriminator.zero_grad()
        self.backward_D()
        self.opt_discriminator.step()
        self.opt_generator.zero_grad()
        self.backward_G()
        self.opt_generator.step()

    def load_models(self):
        net = None
        for pth in self.pths:
            print(os.path.dirname(sys.argv[0])
                  )
            # print(os.listdir('../'))

            network = pth + '.pth'
            network_path = os.path.join('../models/', network)
            net = getattr(self, pth)
            net.load_state_dict(torch.load(network_path))
            # net.cuda()
            net.eval()
    def test_getattr(self):
        a = getattr(self, 'pths')
        print(a)

    def update_learning_rate(self):
        """Update learning rate"""
        for scheduler in self.schedulers:
            scheduler.step()
        lr = self.optimizers[0].param_groups[0]['lr']
        print('learning rate=%.7f' % lr)
