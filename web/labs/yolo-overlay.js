const LABELS = ("person,bicycle,car,motorcycle,airplane,bus,train,truck,boat,traffic light,fire hydrant,stop sign,parking meter,bench,bird,cat,dog,horse,sheep,cow,elephant,bear,zebra,giraffe,backpack,umbrella,handbag,tie,suitcase,frisbee,skis,snowboard,sports ball,kite,baseball bat,baseball glove,skateboard,surfboard,tennis racket,bottle,wine glass,cup,fork,knife,spoon,bowl,banana,apple,sandwich,orange,broccoli,carrot,hot dog,pizza,donut,cake,chair,couch,potted plant,bed,dining table,toilet,tv,laptop,mouse,remote,keyboard,cell phone,microwave,oven,toaster,sink,refrigerator,book,clock,vase,scissors,teddy bear,hair drier,toothbrush").split(",");

export function detectionLabel(box) {
  return `${LABELS[box.classId]} · ${(box.score * 100).toFixed(1)}%`;
}

export function drawDetections(canvas, image, boxes) {
  canvas.width = image.width;
  canvas.height = image.height;
  const context = canvas.getContext("2d");
  context.drawImage(image, 0, 0);
  const fontSize = Math.max(14, Math.round(image.width / 29));
  const labelHeight = fontSize + 8;
  context.lineWidth = Math.max(2, image.width / 240);
  context.font = `bold ${fontSize}px system-ui`;
  context.textBaseline = "top";
  for (const box of boxes) {
    const label = detectionLabel(box);
    const width = context.measureText(label).width + 8;
    const x = Math.min(box.x1, Math.max(0, canvas.width - width));
    const y = Math.max(0, box.y1 - labelHeight);
    context.strokeStyle = "#54f5b9";
    context.strokeRect(box.x1, box.y1, box.x2 - box.x1, box.y2 - box.y1);
    context.fillStyle = "#103c30";
    context.fillRect(x, y, width, labelHeight);
    context.fillStyle = "#ffffff";
    context.fillText(label, x + 4, y + 4);
  }
}
