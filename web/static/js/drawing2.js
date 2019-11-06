var editCanvasArea = document.getElementById("editCanvasArea");
editCanvasArea.style.width = "400px";
editCanvasArea.style.height = "400px";
editCanvasArea.style.padding = "0px";
editCanvasArea.style.margin = "0px";

var resultCanvasArea = document.getElementById("resultCanvasArea");
resultCanvasArea.style.width = "400px";
resultCanvasArea.style.height = "400px";
resultCanvasArea.style.padding = "0px";
resultCanvasArea.style.margin = "0px";

var canvas = document.getElementById("editCanvas");
canvas.style.height = "400px";
canvas.style.width = "380px";

var ctx = canvas.getContext("2d");

var removeRectangleInLine = 0;

console.log("called");

function lines(isErase) {
  if (removeRectangleInLine == 1) {
    canvas.removeEventListener("mousedown", rectMouseDown);
    canvas.removeEventListener("mouseup", rectMouseUp);
    canvas.removeEventListener("mousemove", rectMouseMove);
    canvas.removeEventListener("mouseout", rectMouseout);
  }

  var mouse = { x: 0, y: 0 };

  paint = function() {
    ctx.lineTo(mouse.x, mouse.y);
    ctx.lineWidth = 5;
    ctx.lineJoin = "round";
    ctx.lineCap = "round";
    ctx.strokeStyle = "white";
    ctx.stroke();
  };

  linesMousemove = function(e) {
    var bounds = canvas.getBoundingClientRect();
    mouse.x = e.pageX - bounds.left;
    mouse.y = e.pageY - bounds.top;

    mouse.x /= bounds.width;
    mouse.y /= bounds.height;

    mouse.x *= canvas.width;
    mouse.y *= canvas.height;
    mouse.x = (mouse.x);
    mouse.y = (mouse.y);
  };

  linesMousedown = function() {
    console.log("mouse down");
    ctx.beginPath();
    ctx.moveTo(mouse.x, mouse.y);
    if (isErase) {
      ctx.globalCompositeOperation = "destination-out";
    } else {
      ctx.globalCompositeOperation = "source-over";
    }
    canvas.addEventListener("mousemove", paint, false);
  };

  linesMouseup = function() {
    canvas.removeEventListener("mousemove", paint, false);
  };

  linesMouseout = function() {
    canvas.removeEventListener("mousemove", paint, false);
  };

  canvas.addEventListener("mousedown", linesMousedown, false);
  canvas.addEventListener("mousemove", linesMousemove, false);
  canvas.addEventListener("mouseup", linesMouseup, false);
  canvas.addEventListener("mouseout", linesMouseout, false);
}

var img_truth_tranform = null;

$("#file").change(function () {
    transformTruthImage(this);
});

function transformTruthImage(input) {
    if (input.files && input.files[0]) {
        var reader = new FileReader();

        reader.onload = function (e) {
            img_truth = e.target.result;

            $.ajax({
                type: "POST",
                url: "/transform",
                data: {
                    'img_truth':img_truth,
                },
                success: function(data){
                    img_truth_tranform = data.transformed_img;
                    file_path = data.file_path;
                    $('#editCanvasArea').css('background', 'url(' + img_truth_tranform + ')');
                    $('#editCanvasArea').css('backgroundSize', 'cover');
                }
            });
        };
        reader.readAsDataURL(input.files[0]);
    }
}

var file_path = null;
$("#fill").click(function () {
    var mask = canvas.toDataURL();
    $.ajax({
        type: "POST",
        url: "/fill",
        data: {
            'img_truth':img_truth_tranform,
            'mask': mask,
            'file_path': file_path
        },
        success: function(data){
            $("#resultCanvasArea").css('background', 'url(' + data.final_data + ')');
            $('#resultCanvasArea').css('backgroundSize', 'cover');
        }
    });
});

