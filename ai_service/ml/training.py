import json
import shutil
from dataclasses import dataclass

from .models import build_sequence_model
from .paths import COMPARISON_REPORT, DATA_FILE, HISTORY_REPORT, MODELS_DIR, REPORTS_DIR, ensure_ai_dirs

REQUIRED_ACTIONS = ['view', 'click', 'add_to_cart', 'search', 'purchase', 'remove_from_cart']


@dataclass
class PreparedData:
    train_loader: object
    test_loader: object
    x_test: object
    y_test: object
    action_to_id: dict
    id_to_action: dict


def _import_ml():
    import matplotlib

    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    import pandas as pd
    import torch
    from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support
    from torch.utils.data import DataLoader, TensorDataset

    return {
        'plt': plt,
        'np': np,
        'pd': pd,
        'torch': torch,
        'accuracy_score': accuracy_score,
        'confusion_matrix': confusion_matrix,
        'precision_recall_fscore_support': precision_recall_fscore_support,
        'DataLoader': DataLoader,
        'TensorDataset': TensorDataset,
    }


def prepare_behavior_data(csv_path=DATA_FILE, sequence_length=4, batch_size=64, test_ratio=0.2):
    ml = _import_ml()
    np = ml['np']
    pd = ml['pd']
    torch = ml['torch']
    DataLoader = ml['DataLoader']
    TensorDataset = ml['TensorDataset']

    if not csv_path.exists():
        raise FileNotFoundError(f'Missing data file: {csv_path}')

    df = pd.read_csv(csv_path)
    missing_columns = {'user_id', 'action', 'timestamp'} - set(df.columns)
    if missing_columns:
        raise ValueError(f'Missing required columns: {sorted(missing_columns)}')

    df = df.dropna(subset=['user_id', 'action'])
    df['action'] = df['action'].astype(str).str.strip()
    df = df[df['action'].isin(REQUIRED_ACTIONS)]
    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
    df = df.dropna(subset=['timestamp']).sort_values(['user_id', 'timestamp'])

    actions = sorted(set(REQUIRED_ACTIONS) | set(df['action'].unique()))
    action_to_id = {action: idx for idx, action in enumerate(actions)}
    id_to_action = {idx: action for action, idx in action_to_id.items()}

    sequences = []
    labels = []
    for _user_id, group in df.groupby('user_id'):
        action_ids = [action_to_id[action] for action in group['action'].tolist()]
        if len(action_ids) <= sequence_length:
            continue
        for start in range(0, len(action_ids) - sequence_length):
            sequences.append(action_ids[start:start + sequence_length])
            labels.append(action_ids[start + sequence_length])

    if len(sequences) < 30:
        raise ValueError('Not enough behavior sequences to train. Generate more data first.')

    x = np.array(sequences, dtype=np.int64)
    y = np.array(labels, dtype=np.int64)
    indices = np.arange(len(x))
    rng = np.random.default_rng(42)
    rng.shuffle(indices)
    split_at = max(1, int(len(indices) * (1 - test_ratio)))
    train_idx = indices[:split_at]
    test_idx = indices[split_at:]

    x_train = torch.tensor(x[train_idx], dtype=torch.long)
    y_train = torch.tensor(y[train_idx], dtype=torch.long)
    x_test = torch.tensor(x[test_idx], dtype=torch.long)
    y_test = torch.tensor(y[test_idx], dtype=torch.long)

    train_loader = DataLoader(TensorDataset(x_train, y_train), batch_size=batch_size, shuffle=True)
    test_loader = DataLoader(TensorDataset(x_test, y_test), batch_size=batch_size)
    return PreparedData(train_loader, test_loader, x_test, y_test, action_to_id, id_to_action)


def _train_one_model(model_type, prepared, epochs, learning_rate, hidden_dim, embedding_dim):
    ml = _import_ml()
    torch = ml['torch']
    accuracy_score = ml['accuracy_score']
    precision_recall_fscore_support = ml['precision_recall_fscore_support']
    confusion_matrix = ml['confusion_matrix']

    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    num_actions = len(prepared.action_to_id)
    model = build_sequence_model(model_type, num_actions, embedding_dim=embedding_dim, hidden_dim=hidden_dim).to(device)
    criterion = torch.nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=learning_rate)
    history = {'loss': [], 'accuracy': []}

    for _epoch in range(epochs):
        model.train()
        total_loss = 0.0
        predictions = []
        targets = []
        for batch_x, batch_y in prepared.train_loader:
            batch_x = batch_x.to(device)
            batch_y = batch_y.to(device)
            optimizer.zero_grad()
            logits = model(batch_x)
            loss = criterion(logits, batch_y)
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            predictions.extend(torch.argmax(logits, dim=1).detach().cpu().tolist())
            targets.extend(batch_y.detach().cpu().tolist())
        history['loss'].append(total_loss / max(len(prepared.train_loader), 1))
        history['accuracy'].append(float(accuracy_score(targets, predictions)))

    model.eval()
    test_predictions = []
    test_targets = []
    with torch.no_grad():
        for batch_x, batch_y in prepared.test_loader:
            logits = model(batch_x.to(device))
            test_predictions.extend(torch.argmax(logits, dim=1).cpu().tolist())
            test_targets.extend(batch_y.tolist())

    accuracy = float(accuracy_score(test_targets, test_predictions))
    precision, recall, f1, _support = precision_recall_fscore_support(
        test_targets,
        test_predictions,
        average='weighted',
        zero_division=0,
    )
    matrix = confusion_matrix(test_targets, test_predictions, labels=list(prepared.id_to_action.keys()))
    metrics = {
        'accuracy': accuracy,
        'precision': float(precision),
        'recall': float(recall),
        'f1': float(f1),
    }

    model_path = MODELS_DIR / f'{model_type}_model.pth'
    torch.save(
        {
            'model_type': model_type,
            'state_dict': model.state_dict(),
            'action_to_id': prepared.action_to_id,
            'id_to_action': prepared.id_to_action,
            'sequence_length': int(prepared.x_test.shape[1]),
            'embedding_dim': embedding_dim,
            'hidden_dim': hidden_dim,
            'metrics': metrics,
        },
        model_path,
    )
    return {
        'model_type': model_type,
        'model_path': str(model_path),
        'metrics': metrics,
        'history': history,
        'confusion_matrix': matrix.tolist(),
    }


def _plot_reports(results, best_model_type):
    ml = _import_ml()
    plt = ml['plt']
    np = ml['np']

    epochs = range(1, len(next(iter(results.values()))['history']['loss']) + 1)
    plt.figure(figsize=(8, 5))
    for name, result in results.items():
        plt.plot(epochs, result['history']['loss'], marker='o', label=name.upper())
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.title('Training Loss')
    plt.legend()
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / 'training_loss.png')
    plt.close()

    plt.figure(figsize=(8, 5))
    for name, result in results.items():
        plt.plot(epochs, result['history']['accuracy'], marker='o', label=name.upper())
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.title('Training Accuracy')
    plt.legend()
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / 'training_accuracy.png')
    plt.close()

    names = list(results.keys())
    f1_scores = [results[name]['metrics']['f1'] for name in names]
    accuracies = [results[name]['metrics']['accuracy'] for name in names]
    positions = np.arange(len(names))
    plt.figure(figsize=(8, 5))
    plt.bar(positions - 0.18, accuracies, width=0.36, label='Accuracy')
    plt.bar(positions + 0.18, f1_scores, width=0.36, label='F1')
    plt.xticks(positions, [name.upper() for name in names])
    plt.ylim(0, 1)
    plt.title('Model Comparison')
    plt.legend()
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / 'model_comparison.png')
    plt.close()

    matrix = np.array(results[best_model_type]['confusion_matrix'])
    plt.figure(figsize=(7, 6))
    plt.imshow(matrix, cmap='Blues')
    plt.title(f'Confusion Matrix - {best_model_type.upper()}')
    plt.colorbar()
    plt.xlabel('Predicted')
    plt.ylabel('Actual')
    plt.tight_layout()
    plt.savefig(REPORTS_DIR / 'confusion_matrix.png')
    plt.close()


def train_all_models(csv_path=DATA_FILE, sequence_length=7, epochs=10, batch_size=64, learning_rate=0.003, hidden_dim=64, embedding_dim=16):
    ensure_ai_dirs()
    prepared = prepare_behavior_data(csv_path=csv_path, sequence_length=sequence_length, batch_size=batch_size)
    results = {}
    for model_type in ['rnn', 'lstm', 'bilstm']:
        results[model_type] = _train_one_model(
            model_type=model_type,
            prepared=prepared,
            epochs=epochs,
            learning_rate=learning_rate,
            hidden_dim=hidden_dim,
            embedding_dim=embedding_dim,
        )

    best_f1 = max(result['metrics']['f1'] for result in results.values())
    tie_tolerance = 0.01
    model_rank = {'rnn': 0, 'lstm': 1, 'bilstm': 2}
    candidates = [
        name for name, result in results.items()
        if best_f1 - result['metrics']['f1'] <= tie_tolerance
    ]
    best_model_type = max(
        candidates,
        key=lambda name: (results[name]['metrics']['f1'], results[name]['metrics']['accuracy'], model_rank[name]),
    )
    shutil.copyfile(MODELS_DIR / f'{best_model_type}_model.pth', MODELS_DIR / 'model_best.pth')
    comparison = {
        'best_model': best_model_type,
        'model_best': str(MODELS_DIR / 'model_best.pth'),
        'sequence_length': sequence_length,
        'epochs': epochs,
        'best_selection': {
            'primary_metric': 'weighted_f1',
            'tie_tolerance': tie_tolerance,
            'tie_break': 'prefer sequence-capable architecture when metrics are effectively tied',
        },
        'metrics': {name: result['metrics'] for name, result in results.items()},
        'models': {name: result['model_path'] for name, result in results.items()},
        'reports': {
            'training_accuracy': str(REPORTS_DIR / 'training_accuracy.png'),
            'training_loss': str(REPORTS_DIR / 'training_loss.png'),
            'confusion_matrix': str(REPORTS_DIR / 'confusion_matrix.png'),
            'model_comparison': str(REPORTS_DIR / 'model_comparison.png'),
        },
    }
    COMPARISON_REPORT.write_text(json.dumps(comparison, indent=2), encoding='utf-8')
    HISTORY_REPORT.write_text(json.dumps({name: result['history'] for name, result in results.items()}, indent=2), encoding='utf-8')
    (MODELS_DIR / 'model_best_meta.json').write_text(
        json.dumps({
            'best_model': best_model_type,
            'action_to_id': prepared.action_to_id,
            'id_to_action': prepared.id_to_action,
            'sequence_length': sequence_length,
            'embedding_dim': embedding_dim,
            'hidden_dim': hidden_dim,
        }, indent=2),
        encoding='utf-8',
    )
    _plot_reports(results, best_model_type)
    return comparison
