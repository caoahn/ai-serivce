def build_sequence_model(model_type, num_actions, embedding_dim=16, hidden_dim=64):
    import torch.nn as nn

    class BehaviorSequenceModel(nn.Module):
        def __init__(self):
            super().__init__()
            self.embedding = nn.Embedding(num_actions, embedding_dim)
            if model_type == 'rnn':
                self.encoder = nn.RNN(embedding_dim, hidden_dim, batch_first=True)
                output_dim = hidden_dim
            elif model_type == 'lstm':
                self.encoder = nn.LSTM(embedding_dim, hidden_dim, batch_first=True)
                output_dim = hidden_dim
            elif model_type == 'bilstm':
                self.encoder = nn.LSTM(embedding_dim, hidden_dim, batch_first=True, bidirectional=True)
                output_dim = hidden_dim * 2
            else:
                raise ValueError(f'Unsupported model_type: {model_type}')
            self.classifier = nn.Linear(output_dim, num_actions)

        def forward(self, inputs):
            embedded = self.embedding(inputs)
            output, _hidden = self.encoder(embedded)
            last_step = output[:, -1, :]
            return self.classifier(last_step)

    return BehaviorSequenceModel()
