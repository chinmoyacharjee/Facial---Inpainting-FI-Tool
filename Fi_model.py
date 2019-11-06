
from network_architecture.init_net import *
import os
import torch
import sys
class FI():
    def __init__(self):
        self.pths = ['encoder' , 'generator', 'discriminator', 'discriminator_rec']
        self.pth_dir = "/models/"

        self.encoder = create_encoder(gpu_ids=[0])
        self.generator = create_generator(gpu_ids=[0])
        self.discriminator = create_dicriminator(gpu_ids=[0])
        self.discriminator_rec = create_dicriminator(gpu_ids=[0])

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
        # return net


