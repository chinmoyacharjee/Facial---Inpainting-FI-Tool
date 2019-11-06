
var canvas = document.getElementById('myCanvas');
var ctx = canvas.getContext('2d');

document.getElementById('canvasarea').style.padding = "0px";
document.getElementById('canvasarea').style.paddingBottom = "0px";

var canvasDivWidth = document.getElementById('canvasarea').offsetWidth;
var canvasDivHeight = document.getElementById('canvasarea').offsetHeight;
//
// canvas.setAttribute('width', canvasDivWidth);
// canvas.setAttribute('height', canvasDivHeight);


canvas.style.width ='100%';
canvas.style.height='100%';
// ...then set the internal size to match
canvas.width  = 200;
canvas.height = 200;

ctx.clearRect(0, 0, canvas.width, canvas.height);



var img_truth = null;
var file_path = null;
$("#send").click(function () {
    var mask = canvas.toDataURL();
    $.ajax({
        type: "POST",
        url: "/fill",
        data: {
            'img_truth':img_truth,
            'mask': mask,
            'file_path': file_path
        },
        success: function(data){
            $("#outputarea").css('background', 'url(' + data.final_data + ')');
            $('#outputarea').css('backgroundSize', 'cover');
        }
    });
});

$("#file").change(function () {
    imgTruthImage(this);
});


function imgTruthImage(input) {

    if (input.files && input.files[0]) {
        var reader = new FileReader();

        reader.onload = function (e) {
            img_truth_from_div = e.target.result;

            $.ajax
            ({
                type: "POST",
                url: "/transform",
                data: {
                    'img_truth':img_truth_from_div,
                },
                success: function(data)
                {
                    img_truth = data.transformed_img;
                    file_path = data.file_path;
                    $('#canvasarea').css('background', 'url(' + img_truth + ')');
                    $('#canvasarea').css('backgroundSize', 'cover');
                }
            });
        };
        reader.readAsDataURL(input.files[0]);
    }
}

lines();

var removeRectangleInLine = 0;

function lines() {


    //painting = false;
    //Remove event listeners so line won't draw rectangle
    if (removeRectangleInLine == 1) {
        canvas.removeEventListener('mousedown', rectMouseDown);
        canvas.removeEventListener('mouseup', rectMouseUp);
        canvas.removeEventListener('mousemove', rectMouseMove);
        canvas.removeEventListener('mouseout', rectMouseout);
    };

    //Initialize mouse coordinates to 0,0
    var mouse = { x: 0, y: 0};

    //Paint includes line width, line cap, and color
    paint = function() {
        // console.log(canvas.toDataURL());
        ctx.lineTo(mouse.x, mouse.y);
        ctx.lineWidth = lineWidthRange();
        ctx.lineJoin = 'round';
        ctx.lineCap = "round";
        ctx.strokeStyle = "white";
        ctx.stroke();
    };

    //Find mouse coordinates relative to canvas
    linesMousemove = function(e){
        mouse.x = e.pageX-this.offsetLeft-400+20;
        mouse.y = e.pageY -200+30;
    };

    //User clicks down on canvas to trigger paint
    linesMousedown = function(){
        ctx.beginPath();
        ctx.moveTo(mouse.x, mouse.y);
        if(isErase){
            ctx.globalCompositeOperation="destination-out";

        }
        canvas.addEventListener('mousemove', paint, false);
    };

    //When mouse lifts up, line stops painting
    linesMouseup = function(){
        canvas.removeEventListener('mousemove', paint, false);
    };

    //When mouse leaves canvas, line stops painting
    linesMouseout = function() {
        canvas.removeEventListener('mousemove', paint, false);
    };

    //Event listeners that will trigger the paint functions when
    //mousedown, mousemove, mouseup, mouseout
    canvas.addEventListener('mousedown', linesMousedown, false);
    canvas.addEventListener('mousemove', linesMousemove, false);
    canvas.addEventListener('mouseup', linesMouseup, false);
    canvas.addEventListener('mouseout', linesMouseout, false);

};

var isErase = false;

//Change brush style
var brushstyle;
function changeBrushStyle(obj) {
    switch(obj.id) {
        case "round":
            brushstyle = "round";
            break;
        case "square":
            brushstyle = "butt";
            break;
        case "rough":
            brushstyle = "square";
            break;
    }
};

//Change line width
function lineWidthRange() {
    var widthLine = 10/*document.getElementById("myRange").value */;
    return widthLine;
};

//Clear canvas
function erase() {
    ctx.clearRect(0, 0, canvas.width, canvas.height);

};

// //Save image
// var button = document.getElementById('dwnld');
// button.addEventListener('click', function (e) {
// var dataURL = canvas.toDataURL('image/png');
// button.href = dataURL;

// });

//Rectangle shape
function rectangle() {

    var isMouseDown	=false;
    var startX,startY;

    var rects=[];
    var newRect;

    canvas.addEventListener('mousedown', handleMouseDown, false);
    canvas.addEventListener('mouseup', handleMouseUp, false);
    canvas.addEventListener('mousemove', handleMouseMove, false);
    canvas.addEventListener('mouseout', handleMouseOut, false);

    function handleMouseDown(e){

        e.preventDefault();
        e.stopPropagation();

        startX = e.pageX - this.offsetLeft;
        startY = e.pageY - this.offsetTop;
        isMouseDown=true;
    }

    function handleMouseUp(e){

        e.preventDefault();
        e.stopPropagation();

        mouseX = e.pageX - this.offsetLeft;
        mouseY = e.pageY - this.offsetTop;

        isMouseDown=false;
        rects.push(newRect);

        drawAll();
    }

    function drawAll(){
        ctx.clearRect(0, 0, canvas.width, canvas.height);
        // ctx.drawImage(img, 0, 0, 500, 500);

        ctx.fillStyle = "black";
        ctx.fillStyle = colors;
        for(var i=0;i<rects.length;i++){
            var r=rects[i];
            ctx.fillRect(r.left,r.top,r.right-r.left,r.bottom-r.top);
        }
    }

    function handleMouseOut(e){
        e.preventDefault();
        e.stopPropagation();

        mouseX = e.pageX - this.offsetLeft;
        mouseY = e.pageY - this.offsetTop;

        isMouseDown=false;
    }

    function handleMouseMove(e){
        if(!isMouseDown){return;}
        e.preventDefault();
        e.stopPropagation();

        mouseX = e.pageX - this.offsetLeft;
        mouseY = e.pageY - this.offsetTop;

        newRect={
            left:Math.min(startX,mouseX),
            right:Math.max(startX,mouseX),
            top:Math.min(startY,mouseY),
            bottom:Math.max(startY,mouseY),
        }

        drawAll();

        ctx.fillStyle = "black";
        ctx.fillStyle = colors;
        ctx.fillRect(startX,startY,mouseX-startX,mouseY-startY);

    }
};

//Triangle shape
function triangle() {
    removeRectangleInLine = 1;

    canvas.removeEventListener('mousedown', linesMousedown, false);
    canvas.removeEventListener('mousemove', linesMousemove, false);
    canvas.removeEventListener('mouseup', linesMouseup, false);
    canvas.removeEventListener('mouseout', linesMouseout, false);

    //Initialize mouse coordinates to 0,0
    var mouse = {x: 0, y: 0};

    var startX= startY = 0;
    var width = 0;
    //Draw triangle
    draw = function() {
        ctx.clearRect(0, 0, canvas.width, canvas.height); //clear canvas

        ctx.fillStyle = "black";
        ctx.fillStyle = colors;
        ctx.arc(mouse.x, mouse.y, Math.abs(mouse.w), 0,  2 * Math.PI);
        ctx.fill();

    };

    //Find mouse coordinates relative to canvas
    rectMouseMove = function(e) {

        width = Math.min(mouse.x, startX);


        mouse.w = (e.pageX - this.offsetLeft) - mouse.x;
        mouse.h = (e.pageY - this.offsetTop) - mouse.y ;
    };

    //User clicks down on canvas to trigger draw
    rectMouseDown = function(e) {
        ctx.beginPath();
        mouse.x = e.pageX - this.offsetLeft;
        mouse.y = e.pageY - this.offsetTop;
        startX = mouse.x;
        startY = mouse.y;
        canvas.addEventListener('mousemove', draw, false);
    };

    //When mouse lifts up, line stops drawing
    rectMouseUp = function() {
        canvas.removeEventListener('mousemove', draw, false);
    };

    //When mouse leaves canvas, line stops drawing
    rectMouseout = function() {
        canvas.removeEventListener('mousemove', draw, false);
    };

    //Event listeners that will trigger the draw functions when
    //mousedown, mousemove, mouseup, mouseout
    canvas.addEventListener('mousedown', rectMouseDown, false);
    canvas.addEventListener('mouseup', rectMouseUp, false);
    canvas.addEventListener('mousemove', rectMouseMove, false);
    canvas.addEventListener('mouseout', rectMouseout, false);


};



