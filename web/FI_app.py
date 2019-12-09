import base64
from flask import Flask, render_template, request
import Fill as fills
from flask import jsonify
import util


app = Flask(__name__)

model = fills.init_model()


@app.route('/')
def index():
    return render_template('index copy.html')

@app.route('/crop')
def crop():
    return render_template('crop.html')

@app.route('/temp', methods=["POST"])
def temp():
    img_truth_data = request.form.get('file_data')
    img_truth_data_split = img_truth_data.split(',')[1]
    print(img_truth_data_split)
    base64_str, file_path = fills.transform_truth_image(str(img_truth_data_split))

    data = {
        "transformed_img": "data:image/png;base64," + base64_str.decode("utf-8"),
        "file_path": file_path
    }
    print(data)
    return render_template('index copy.html', transform_img = "data:image/png;base64," + base64_str.decode("utf-8"), file_path = file_path)



@app.route('/fill', methods=["POST"])
def fill():
    mask_data = request.form['mask']
    img_truth_data = request.form['img_truth']
    file_path = request.form['file_path']
    mask_file_path = util.make_mask_file_path(file_path)
    final_file_path = util.make_final_file_path(file_path)

    mask_data_split = mask_data.split(',')[1]
    util.save_in_input(mask_data_split, mask_file_path)
    final_data = fills.fill(file_path, mask_file_path, final_file_path)
    data = {
        "final_data": "data:image/png;base64," + final_data.decode("utf-8"),
    }
    return jsonify(data)


@app.route('/transform', methods=["POST"])
def transform_img():
    img_truth_data = request.form['img_truth']
    img_truth_data_split = img_truth_data.split(',')[1]
    base64_str, file_path = fills.transform_truth_image(str(img_truth_data_split))

    data = {
        "transformed_img" : "data:image/png;base64," + base64_str.decode("utf-8"),
        "file_path": file_path
    }   
    return jsonify(data)


if __name__ == "__main__":
    app.run(debug=True)

# http://perfectionkills.com/exploring-canvas-drawing-techniques/