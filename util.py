
import  random
import string
import base64
def random_string():
    return ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(16))

def random_file_name():
    return random_string() + '.png'

def make_mask_file_path(file_path):
    return file_path[:-4] + "_mask" + file_path[-4:]

def make_final_file_path(file_path):
    return file_path[:-4] + "_final" + file_path[-4:]

def save_in_input(data, filename):
    imgdata = base64.b64decode(data)
    with open(filename, 'wb') as f:
        f.write(imgdata)
