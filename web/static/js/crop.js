
var stcanvas = null;
var ctx = null;
var croppedCanvas = null;
var croppedctx = null;
var src = null;
var hiddenCanvas = null;
var hiddenctx = null;

// chnageBackground("editCanvasArea", "no_image.png");
pic_image = new Image();
pic_image.src = src;


function buildcanvas() {
    var editCanvasArea = document.getElementById("editCanvasArea");
    var croppedCanvasArea = document.getElementById("croppedCanvasArea");
	editCanvasArea.style.height = "500px";
	editCanvasArea.style.padding = "0px";
    croppedCanvasArea.style.margin = "0px";
    
    stcanvas = document.getElementById('stcanvas');
    ctx = stcanvas.getContext('2d');

    croppedCanvas = document.getElementById('croppedCanvas');
    croppedctx = croppedCanvas.getContext('2d');   
    
    hiddenCanvas = document.getElementById("hidden_canvas");
    hiddenctx = hiddenCanvas.getContext('2d');

    make_pic(ctx);
}

function prep_image() {
    pic_i = stcanvas.width;
    xfact = pic_i / stcanvas.width;
    return xfact;
}

var moveXAmount=0;
var moveYAmount=0;
var isDragging=false;
var prevX = 220;
var prevY = 220;

var imageSelected = false;
function make_pic(ctx) {
    
    if(imageSelected){
        ctx.clearRect(0, 0, 580, 500);
        croppedctx.clearRect(0, 0, 500, 500);

        mask_image = new Image();
        mask_image.src = '.ss./img/crop_rect3.png';
        ctx.drawImage(mask_image, 40, 0, 500, 500)
        ctx.save();
        pic_image = new Image();
        pic_image.src = src;
        xfact = prep_image();
        var im_width = parseInt(pic_image.width + $('#resize').slider('value') / xfact);
        var im_height = parseInt(pic_image.height + $('#resize').slider('value') / xfact);    
        ctx.translate(stcanvas.width/2, stcanvas.height/2);

        ctx.rotate($('#rotat').slider('value') * Math.PI / 360);
        // hiddenctx.rotate($('#rotat').slider('value') * Math.PI / 360);
        ctx.globalCompositeOperation = "destination-over";
        // hiddenctx.globalCompositeOperation = "destination-over";

        ctx.drawImage(pic_image, -stcanvas.width / 2 + moveXAmount, -stcanvas.height / 2 + moveYAmount, im_width, im_height);
        
        // hiddenctx.drawImage(pic_image, -hiddenCanvas.width / 2 + (moveXAmount -290), -hiddenCanvas.height / 2 + (moveYAmount - 250), im_width, im_height);
        
        croppedctx.drawImage(stcanvas, 182-(115-40)+1, 118-50+1, 400, 400, 0, 0, 400, 400);

        // croppedctx.drawImage(hiddenCanvas, 116, 51, 348, 348, 0, 0, 350, 350);        
        ctx.restore();
        // hiddenctx.restore();
    }
}

$("#img_resize").on('keyup mouseup change', function(){
    $("#resize").slider('value', parseInt($("#img_resize").val()));
    buildcanvas();    
});

$("#img_rotate").on('keyup mouseup change', function(){
    $("#rotat").slider('value', parseInt($("#img_rotate").val()));
    buildcanvas();
});

$("#zoom_in").click(function(){
    $("#img_resize").val(parseInt($("#img_resize").val())+20);
    $("#resize").slider('value', parseInt($("#img_resize").val()));
    buildcanvas();

});

$("#zoom_out").click(function(){
    $("#img_resize").val(parseInt($("#img_resize").val())-20);
    $("#resize").slider('value', parseInt($("#img_resize").val()));
    buildcanvas();
});

$("#left_rotate").click(function(){
    if(parseInt($("#img_rotate").val())+90<=360){
        $("#img_rotate").val(parseInt($("#img_rotate").val())+90);
        $("#rotat").slider('value', parseInt($("#img_rotate").val()));
        buildcanvas();
    }
});

$("#right_rotate").click(function(){
    if(parseInt($("#img_rotate").val())-90>=-360){
        $("#img_rotate").val(parseInt($("#img_rotate").val())-90);
        $("#rotat").slider('value', parseInt($("#img_rotate").val()));
        buildcanvas();
    }    
});

$("#cropbtn").click(function(){
    var data_url = croppedCanvas.toDataURL("image/png");
    $("#file_data").val(data_url);
});

$("#stcanvas").mousedown(function(){
    isDragging = true;
    prevX=0;
    prevY=0;
});

$(window).mouseup(function(){
    isDragging = false;
    prevX=0;
    prevY=0;
    
});

$(window).mousemove(function(event) {
    
    if( isDragging == true ){
        if( prevX>0 || prevY>0){
            moveXAmount += event.pageX - prevX;
            moveYAmount += event.pageY - prevY;
            buildcanvas();
        }
        prevX = event.pageX;
        prevY = event.pageY;
    }
});

$("#rotat").slider({
    value: 0,
    min: -360,
    max: 360,
    step: 1,
    slide: function (event, ui) {        
        $('#img_rotate').val(ui.value);
        buildcanvas();
    }

});

$("#resize").slider({
    value: 0,
    min: -1500,
    max: 1500,
    step: 1,
    slide: function (event, ui) {
        $('#img_resize').val(ui.value);
        buildcanvas();
    }

});
buildcanvas();


$(function () {
    $("#img_resize").keydown(function () {
      // Save old value.
      if (!$(this).val() || (parseInt($(this).val()) <= 1500 && parseInt($(this).val()) >= -1500))
      $(this).data("old", $(this).val());
    });
    $("#img_resize").keyup(function () {
      // Check correct, else revert back to old value.
      if (!$(this).val() || (parseInt($(this).val()) <= 1500 && parseInt($(this).val()) >= -1500))
        ;
      else
        $(this).val($(this).data("old"));
    });
});

$(function () {
    $("#img_rotate").keydown(function () {
      // Save old value.
      if (!$(this).val() || (parseInt($(this).val()) <= 360 && parseInt($(this).val()) >= -360))
      $(this).data("old", $(this).val());
    });
    $("#img_rotate").keyup(function () {
      // Check correct, else revert back to old value.
      if (!$(this).val() || (parseInt($(this).val()) <= 360 && parseInt($(this).val()) >= -360))
        ;
      else
        $(this).val($(this).data("old"));
    });
  });

$("#file").on("change", function(){
    // buildcanvas();
    console.log("called");
    
    if ( this.files && this.files[0] ) {
        console.log("calledw");

        var FR = new FileReader();
        FR.onload = function(e) {
            src = e.target.result;
            imageSelected = true;  
            make_pic(ctx);
            $("#croppedCanvas").css('background', "url('../img/abstract.png')");
            $("#editCanvasArea").css('background-repeat', "no-repeat");
            $("#editCanvasArea").css('background-size', "cover");
            $("#editCanvasArea").css('-webkit-background-size', "cover");
            $("#editCanvasArea").css('-moz-background-size', "cover");
            $("#editCanvasArea").css('-o-background-size', "cover");

            $("#croppedCanvas").css('background', "url('../img/abstract.png')");
            $("#croppedCanvas").css('background-repeat', "no-repeat");
            $("#croppedCanvas").css('background-size', "cover");
            $("#croppedCanvas").css('-webkit-background-size', "cover");
            $("#croppedCanvas").css('-moz-background-size', "cover");
            $("#croppedCanvas").css('-o-background-size', "cover");   
        };       
        FR.readAsDataURL( this.files[0] );
    }
    // buildcanvas();

});