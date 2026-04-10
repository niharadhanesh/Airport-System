from django.db import models

# Create your models here.

class Airport(models.Model):
    # The name of the airport, ensuring each entry is unique
    name = models.CharField(max_length=10, unique=True)

    def __str__(self):
        return self.name


class Route(models.Model):
    # The starting airport for this connection
    parent = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='routes')
    
    # The destination airport for this connection
    child = models.ForeignKey(Airport, on_delete=models.CASCADE)
    
    # Defines the placement or type of connection (e.g., 'left', 'right')
    position = models.CharField(max_length=10)  
    
    # The travel time or cost associated with this route
    duration = models.IntegerField()