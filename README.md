# Candle
An imperative, event driven, graphical programming language geared towards children and education.

## Code Example
```
color = blue

every frame do
    clear
    draw ellipse sized (10, 10) colored color at (width / 2, height / 2)

every mouse left click do
    if color == blue do
        color = red
    otherwise do
        color = blue
```