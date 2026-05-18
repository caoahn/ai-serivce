import { BrainCircuit, Check, Search, Sparkles } from 'lucide-react';
import React, { useState } from 'react';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';
import PageHeader from '../components/PageHeader';

export default function AiPage() {
  const { user } = useAuth();
  const [output, setOutput] = useState(null);
  const [loadingAction, setLoadingAction] = useState('');
  const [statusMessage, setStatusMessage] = useState('');
  const [trainSettings, setTrainSettings] = useState({ epochs: 10, sequence_length: 7 });

  async function run(action) {
    const messages = {
      generate: 'Đang sinh dữ liệu hành vi có pattern mua sắm...',
      train: `Đang train RNN, LSTM và BiLSTM trong ${trainSettings.epochs} epochs...`,
      evaluate: 'Đang đọc báo cáo đánh giá model mới nhất...',
      predict: 'Đang dự đoán hành động tiếp theo từ chuỗi mẫu...',
    };

    setLoadingAction(action);
    setStatusMessage(messages[action]);
    setOutput(null);
    try {
      if (action === 'generate') setOutput(await api.generateAiData());
      if (action === 'train') setOutput(await api.trainAi(trainSettings));
      if (action === 'evaluate') setOutput(await api.evaluateAi());
      if (action === 'predict') {
        setOutput(await api.predictAction({ user_id: user?.id || 1, actions: ['search', 'view', 'click', 'view'] }));
      }
      setStatusMessage('Hoàn tất.');
    } catch (error) {
      setOutput({ error: error.message });
      setStatusMessage('Request bị lỗi.');
    } finally {
      setLoadingAction('');
    }
  }

  const isBusy = Boolean(loadingAction);
  const bestModel = output?.best_model || output?.model;

  return (
    <>
      <PageHeader
        title="AI Admin"
        subtitle="Sinh data, train model chuỗi hành vi và kiểm thử dự đoán cho hệ thống recommendation."
      />

      <section className="ai-status-panel">
        <div>
          <strong>Quy trình train</strong>
          <p>
            Bấm Generate data trước để tạo hành vi có pattern, sau đó Train. Trong lúc train, giao diện sẽ khóa nút và
            hiện trạng thái để tránh gửi nhiều job cùng lúc.
          </p>
        </div>
        <div className="ai-setting-grid">
          <label>
            <span>Epochs</span>
            <input
              type="number"
              min="1"
              max="50"
              value={trainSettings.epochs}
              onChange={(event) => setTrainSettings({ ...trainSettings, epochs: Number(event.target.value) || 1 })}
              disabled={isBusy}
            />
          </label>
          <label>
            <span>Sequence</span>
            <input
              type="number"
              min="3"
              max="10"
              value={trainSettings.sequence_length}
              onChange={(event) =>
                setTrainSettings({ ...trainSettings, sequence_length: Number(event.target.value) || 5 })
              }
              disabled={isBusy}
            />
          </label>
        </div>
      </section>

      <div className="ai-actions">
        <button onClick={() => run('generate')} disabled={isBusy}>
          <Sparkles size={18} /> Generate data
        </button>
        <button onClick={() => run('train')} disabled={isBusy}>
          <BrainCircuit size={18} /> Train
        </button>
        <button onClick={() => run('evaluate')} disabled={isBusy}>
          <Check size={18} /> Evaluate
        </button>
        <button onClick={() => run('predict')} disabled={isBusy}>
          <Search size={18} /> Predict
        </button>
      </div>

      <div className={`train-state ${isBusy ? 'busy' : ''}`}>
        {isBusy && <span className="spinner" />}
        <span>{statusMessage || 'Sẵn sàng.'}</span>
        {bestModel && <strong>Best/model: {bestModel}</strong>}
      </div>

      <pre className="json-panel">{output ? JSON.stringify(output, null, 2) : 'Chưa có output.'}</pre>
    </>
  );
}
