import { Bot, MessageCircle, Send, X } from 'lucide-react';
import React, { useEffect, useRef, useState } from 'react';
import { Link } from 'react-router-dom';

import { api } from '../api';
import { useAuth } from '../auth/AuthContext';

export default function ChatWidget() {
  const { user } = useAuth();
  const [open, setOpen] = useState(false);
  const [message, setMessage] = useState('Gợi ý sản phẩm cho tôi');
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(false);
  const bodyRef = useRef(null);

  useEffect(() => {
    if (!open || !user) return;
    api.chatHistory(user.id).then(setItems).catch(console.error);
  }, [open, user?.id]);

  useEffect(() => {
    bodyRef.current?.scrollTo({ top: bodyRef.current.scrollHeight, behavior: 'smooth' });
  }, [items, loading]);

  async function send(event) {
    event?.preventDefault();
    const trimmed = message.trim();
    if (!trimmed || !user) return;

    setLoading(true);
    setMessage('');
    try {
      const response = await api.chat({ user_id: user.id, message: trimmed });
      setItems((current) => [...current, response]);
    } catch (error) {
      setItems((current) => [
        ...current,
        { id: `error-${Date.now()}`, message: trimmed, answer: error.message, source: 'Lỗi kết nối' },
      ]);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <button className="chat-fab" onClick={() => setOpen(true)} aria-label="Mở tư vấn AI">
        <MessageCircle size={24} />
      </button>

      {open && (
        <aside className="chat-widget">
          <header>
            <div>
              <strong>Tư vấn mua hàng</strong>
              <span>AI gợi ý theo sản phẩm, giá và hành vi mua sắm</span>
            </div>
            <button className="icon-button" onClick={() => setOpen(false)} aria-label="Đóng chat">
              <X size={18} />
            </button>
          </header>

          {!user ? (
            <div className="chat-auth">
              <Bot size={34} />
              <p>Đăng nhập để chatbot xem giỏ hàng, đơn hàng và tư vấn sát nhu cầu hơn.</p>
              <Link className="button primary" to="/login" onClick={() => setOpen(false)}>
                Đăng nhập
              </Link>
            </div>
          ) : (
            <>
              <div className="chat-widget-body" ref={bodyRef}>
                {!items.length && (
                  <div className="bubble bot">
                    Xin chào {user.username}, bạn cần tìm sản phẩm theo ngân sách, danh mục hay giá cao nhất?
                    <small>AI tư vấn</small>
                  </div>
                )}
                {items.map((item) => (
                  <div className="chat-item" key={item.id || `${item.message}-${item.answer}`}>
                    <div className="bubble user">{item.message}</div>
                    <div className="bubble bot">
                      {item.answer}
                      <small>{item.source || 'AI tư vấn'}</small>
                    </div>
                  </div>
                ))}
                {loading && (
                  <div className="bubble bot typing">
                    <span className="spinner small" /> Đang phân tích sản phẩm phù hợp...
                  </div>
                )}
              </div>
              <form className="chat-widget-input" onSubmit={send}>
                <input
                  value={message}
                  onChange={(event) => setMessage(event.target.value)}
                  placeholder="Hỏi: sản phẩm giá cao nhất, gợi ý balo..."
                />
                <button className="button primary" disabled={loading || !message.trim()}>
                  <Send size={17} />
                </button>
              </form>
            </>
          )}
        </aside>
      )}
    </>
  );
}
