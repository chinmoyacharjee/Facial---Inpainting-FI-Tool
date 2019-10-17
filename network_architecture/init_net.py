
import torch
from torch.nn import init
from network_architecture.Encoder import Encoder
from network_architecture.Generator import Generator
from network_architecture.Discriminator import Discriminator

def init_weights(net):
    """Get different initial method for the network weights"""
    def init_func(m):
        gain = 0.02
        classname = m.__class__.__name__
        if hasattr(m, 'weight') and (classname.find('Conv')!=-1 or classname.find('Linear')!=-1):
            init.orthogonal_(m.weight.data, gain=gain)
        elif classname.find('BatchNorm2d') != -1:
            init.normal_(m.weight.data, 1.0, 0.02)
            init.constant_(m.bias.data, 0.0)

    print('initialize network with %s' % 'orthogonal')
    net.apply(init_func)

def print_network(net):
    """print the network"""
    num_params = 0
    for param in net.parameters():
        num_params += param.numel()
    print(net)
    print('total number of parameters: %.3f M' % (num_params/1e6))


def init_net(net, gpu_ids=[0]):
    """print the network structure and initial the network"""
    print_network(net)

    if len(gpu_ids) > 0:
        assert(torch.cuda.is_available())
        net.cuda()
        net = torch.nn.DataParallel(net, gpu_ids)
    init_weights(net)
    return net


def create_encoder(gpu_ids=[]):
    return init_net(net = Encoder(), gpu_ids=gpu_ids)

def create_generator(gpu_ids=[]):
    return init_net(net = Generator(), gpu_ids = gpu_ids)

def create_dicriminator(gpu_ids=[]):
    return init_net(net = Discriminator(), gpu_ids = gpu_ids)

