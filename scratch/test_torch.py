import torch
print("Torch imported")
import torchvision.models as torchvision_models
print("Torchvision models imported")
device = torch.device("cpu")
model = torchvision_models.resnet18(weights=None)
print("Model initialized")
model_path = "model/bcn20000_model_8classes.pth"
state_dict = torch.load(model_path, map_location=device)
print("State dict loaded")
model.load_state_dict(state_dict)
print("Success")
