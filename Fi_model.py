
from network_architecture.init_net import *

class FI():
    def __init__(self):
        self.pths = ['E', 'G', 'D', 'D_rec']
        self.pth_dir = "/models/"

        encoder = create_encoder(gpu_ids=[0])
        generator = create_generator(gpu_ids=[0])
        discriminator1 = create_dicriminator(gpu_ids=[0])
        discriminator2 = create_dicriminator(gpu_ids=[0])



    def load_models(self):
        for pth in self.pths:
            path = self.pth_dir + 'FI/' + pth

    def test_getattr(self):
        a = getattr(self, 'pths')
        print(a)

