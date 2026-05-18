from .models import build_sequence_model
from .paths import MODELS_DIR


def predict_next_action(actions, model_path=None):
    import torch

    path = model_path or (MODELS_DIR / 'model_best.pth')
    if not path.exists():
        raise FileNotFoundError(f'Missing trained model: {path}')

    checkpoint = torch.load(path, map_location='cpu')
    action_to_id = checkpoint['action_to_id']
    id_to_action = {int(key): value for key, value in checkpoint['id_to_action'].items()}
    sequence_length = int(checkpoint['sequence_length'])
    fallback_action = 'view' if 'view' in action_to_id else next(iter(action_to_id))

    normalized = [action if action in action_to_id else fallback_action for action in actions]
    if not normalized:
        normalized = [fallback_action]
    normalized = normalized[-sequence_length:]
    while len(normalized) < sequence_length:
        normalized.insert(0, fallback_action)

    model = build_sequence_model(
        checkpoint['model_type'],
        len(action_to_id),
        embedding_dim=int(checkpoint.get('embedding_dim', 16)),
        hidden_dim=int(checkpoint.get('hidden_dim', 64)),
    )
    model.load_state_dict(checkpoint['state_dict'])
    model.eval()

    tensor = torch.tensor([[action_to_id[action] for action in normalized]], dtype=torch.long)
    with torch.no_grad():
        probabilities = torch.softmax(model(tensor), dim=1)[0]
    confidence, predicted_id = torch.max(probabilities, dim=0)
    return {
        'predicted_next_action': id_to_action[int(predicted_id.item())],
        'confidence': round(float(confidence.item()), 4),
        'model': checkpoint['model_type'],
        'input_sequence': normalized,
    }
