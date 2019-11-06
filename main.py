
# options = {
# "batchSize": 8,
# "checkpoints_dir": "./checkpoints",
# "display_id": 1,
# "display_port": 8095,
# "display_single_pane_ncols": 0,
# "display_winsize": 256,
# "fineSize": [256, 256],
# "gpu_ids": 0,
# "how_many": 50,
# "img_file": "/data/dataset/train",
# "isTrain": False,
# "loadSize": [266, 266],
# "mask_file": None,
# "mask_type": [1, 2],
# "model": "pluralistic",
# "nThreads": 8,
# "name": "experiment_name",
# "no_augment": False
# "no_flip": False
# "no_rotation": False
# "no_shuffle": False
# "nsampling": 50
# "ntest": inf
# "output_scale": 4
# phase: test
# resize_or_crop: resize_and_crop
# results_dir: ./results/
# save_number: 10
# which_iter: latest
#
# }
import Fill as fill
import Fi_model
if __name__ == "__main__":
    fill.test()
    # fill.init_fill()
    # fi = Fi_model.FI()
    # fi.save_dict()
    # fi.save_dict()
    # fi.check_value()