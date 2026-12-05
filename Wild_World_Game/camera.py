
class Camera:
    def __init__(self, width):
        self.x = 0.0
        self.width = width

    def update(self, target_x, screen_width):
        desired = target_x - screen_width * 0.42
        self.x = max(0, min(self.width - screen_width, desired))
