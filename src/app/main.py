from fastapi import FastAPI, HTTPException

app = FastAPI()

@app.get('/')
def root():
    return {'Welcome to FastAPI!'}

@app.get('/hello')
def greet_hello(name:str = 'World'):
    return f"Hello, {name}!"

colors = { 1: "blue",2: "pink",3: "black" }

@app.get("/colors")
def get_colors():
    return colors

@app.get("/colors/{color_id}")
def get_color(color_id: int):
    if color_id not in colors:
        raise HTTPException(status_code=404, detail="Color not found")
    return {color_id: colors[color_id]}

@app.post("/colors/{color_id}/{color_name}", status_code=201)
def add_color(color_id: int, color_name: str):
    if color_id in colors:
        raise HTTPException(status_code=400, detail="Color ID already exists")
    colors[color_id] = color_name
    return {"message": "Color added", "colors": colors}

@app.put("/colors/{color_id}/{new_color}")
def update_color(color_id: int, new_color: str):
    if color_id not in colors:
        raise HTTPException(status_code=404, detail="Color not found")
    old = colors[color_id]
    colors[color_id] = new_color
    return {
        "message": "Color updated",
        "old": old,
        "new": new_color,
        "colors": colors
    }

@app.delete("/colors/{color_id}")
def delete_color(color_id: int):
    if color_id not in colors:
        raise HTTPException(status_code=404, detail="Color not found")
    removed = colors.pop(color_id)
    return {
        "message": "Color deleted",
        "removed": removed,
        "colors": colors
    }
