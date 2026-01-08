class Logger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def log(self, message: str) -> None:
        print(f"[LOG] {message}")


def main():
    a = Logger()
    b = Logger()

    print("Same instance?", a is b)  # True
    a.log("Hello from a")
    b.log("Hello from b")


if __name__ == "__main__":
    main()
