import pygame

from settings import COLORS

class Slider:
    def __init__(self, surface):
        self.width = 200
        self.height = 10

        self.surface = surface
        self.rect = pygame.Rect(300, 300, self.width, self.height)
        self.handle_width = self.height * 2
        self.handle_height = self.height * 2
        self.min_value = 0.0
        self.max_value = 1.0
        self.value = 0.5
        self.dragging = False
        
        # Calculate handle position
        self.handle_x = self.value_to_position()
        self.handle_y = 300 + (self.height - self.handle_height) // 2
        self.handle_rect = pygame.Rect(self.handle_x, self.handle_y, 
                                     self.handle_width, self.handle_height)
    
    def value_to_position(self):
        """Convert current value to handle x position"""
        normalized = (self.value - self.min_value) / (self.max_value - self.min_value)
        return self.rect.x + int(normalized * (self.rect.width - self.handle_width))
    
    def position_to_value(self, x_pos):
        """Convert handle x position to value"""
        normalized = (x_pos - self.rect.x) / (self.rect.width - self.handle_width)
        return self.min_value + normalized * (self.max_value - self.min_value)
    
    def handle_event(self, event):
        """Handle mouse events for the slider"""
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                if self.handle_rect.collidepoint(event.pos):
                    self.dragging = True
        
        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left click released
                self.dragging = False
        
        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                mouse_x = event.pos[0]
                # Constrain handle movement within slider bounds
                new_x = max(self.rect.x, 
                          min(mouse_x - self.handle_width//2,
                              self.rect.right - self.handle_width))
                self.handle_rect.x = new_x
                # Update value based on handle position
                self.value = max(0.0, min(1.0, self.position_to_value(new_x)))
                return True  # Value changed
        return False  # Value unchanged
    
    def draw(self, x, y, value):
        """Draw the slider and handle"""
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.value = value
        # Draw slider background
        pygame.draw.rect(self.surface, (100, 100, 100), self.rect)
        
        # Draw filled portion
        filled_width = self.handle_rect.centerx - self.rect.x
        filled_rect = pygame.Rect(self.rect.x, self.rect.y, 
                                filled_width, self.rect.height)
        pygame.draw.rect(self.surface, COLORS["buttons"]["default"], filled_rect)
        
        # Draw handle
        pygame.draw.rect(self.surface, (200, 200, 200), self.handle_rect)
        
        # Draw border
        pygame.draw.rect(self.surface, (50, 50, 50), self.rect, 2)
