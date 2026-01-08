class Circle:
    def draw(self) -> str:
        return "Drawing Circle"


class Square:
    def draw(self) -> str:
        return "Drawing Square"


class ShapeFactory:
    @staticmethod
    def get_shape(shape_type: str):
        shape_type = shape_type.lower().strip()

        if shape_type == "circle":
            return Circle()
        if shape_type == "square":
            return Square()

        raise ValueError(f"Unknown shape: {shape_type}")


def main():
    shape1 = ShapeFactory.get_shape("circle")
    print(shape1.draw())

    shape2 = ShapeFactory.get_shape("square")
    print(shape2.draw())


if __name__ == "__main__":
    main()
