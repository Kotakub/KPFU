def bresenham():
    x0 = 2
    y0 = 2
    x1 = 6
    y1 = 8
    points = []
    deltaX = abs(x1 - x0)
    deltaY = abs(y1 - y0)
    stepX = 1 if x0 < x1 else -1
    stepY = 1 if y0 < y1 else -1
    error = deltaX - deltaY

    while True:
        points.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        error2 = error * 2
        print(f"{error2}={error}*2")
        if error2 > -deltaY:
            error -= deltaY
            x0 += stepX
            print(f"{error}={error}-{deltaY}")
        if error2 < deltaX:
            error += deltaX
            y0 += stepY
            print(f"{error}={error}+{deltaX}")
        print(x0, y0)

    return points


print(bresenham())
