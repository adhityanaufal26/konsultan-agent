'use client';

import Link from 'next/link';
import { useState } from 'react';
import { ArrowLeft, Send, Sparkles } from 'lucide-react';

type Message = { role: 'user' | 'assistant'; content: string };

export default function ChatPage() {
  const [started, setStarted] = useState(false);
  const [idea, setIdea] = useState('');
  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState('');
  const [loading, setLoading] = useState(false);

  async function startSession() {
    if (idea.trim().length < 10) return;
    setLoading(true);
    try {
      // TODO (Phase 3): call POST /api/sessions
      setMessages([
        { role: 'user', content: idea },
        {
          role: 'assistant',
          content:
            'Hai! Ide bisnismu menarik. (Mock reply — intake agent akan diaktifkan di Phase 3.)\n\nUntuk mulai, boleh ceritakan: siapa target utama pelangganmu?',
        },
      ]);
      setStarted(true);
    } finally {
      setLoading(false);
    }
  }

  async function sendMessage() {
    if (!draft.trim()) return;
    const userMsg: Message = { role: 'user', content: draft };
    setMessages((m) => [...m, userMsg]);
    setDraft('');
    setLoading(true);
    try {
      // TODO (Phase 3): stream from backend WebSocket
      setTimeout(() => {
        setMessages((m) => [
          ...m,
          {
            role: 'assistant',
            content: '(Mock) Terima kasih! Modal awalnya kira-kira berapa?',
          },
        ]);
        setLoading(false);
      }, 400);
    } catch {
      setLoading(false);
    }
  }

  return (
    <main className="mx-auto flex min-h-screen max-w-3xl flex-col px-4 py-6">
      <header className="mb-6 flex items-center justify-between">
        <Link
          href="/"
          className="inline-flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground"
        >
          <ArrowLeft className="h-4 w-4" /> Kembali
        </Link>
        <div className="inline-flex items-center gap-2 text-sm">
          <Sparkles className="h-4 w-4 text-primary" />
          <span className="font-medium">PlanMate Intake</span>
        </div>
      </header>

      {!started ? (
        <section className="flex flex-1 flex-col items-center justify-center text-center">
          <h1 className="text-3xl font-bold md:text-4xl">Ceritakan ide bisnismu</h1>
          <p className="mt-3 max-w-lg text-muted-foreground">
            Satu paragraf cukup. AI akan tanya-balik untuk lengkapi detail.
          </p>
          <div className="mt-8 w-full max-w-xl">
            <textarea
              value={idea}
              onChange={(e) => setIdea(e.target.value)}
              placeholder="Contoh: Mau buka coffee shop specialty di sekitar UGM Jogja. Target: mahasiswa + young professional. Modal Rp 80 juta."
              rows={5}
              className="w-full rounded-lg border border-border bg-background p-4 text-base shadow-sm outline-none ring-offset-background placeholder:text-muted-foreground focus:ring-2 focus:ring-ring"
            />
            <button
              onClick={startSession}
              disabled={loading || idea.trim().length < 10}
              className="mt-4 inline-flex h-12 w-full items-center justify-center rounded-lg bg-primary text-base font-semibold text-primary-foreground shadow-sm transition hover:opacity-90 disabled:opacity-50"
            >
              {loading ? 'Memulai…' : 'Mulai'}
            </button>
            <p className="mt-3 text-xs text-muted-foreground">
              Minimal 10 karakter. Session tersimpan otomatis.
            </p>
          </div>
        </section>
      ) : (
        <section className="flex flex-1 flex-col">
          <div className="flex-1 space-y-4 overflow-y-auto pb-4">
            {messages.map((m, i) => (
              <Bubble key={i} role={m.role} content={m.content} />
            ))}
            {loading && <Bubble role="assistant" content="…" />}
          </div>
          <div className="sticky bottom-0 mt-4 flex gap-2 border-t border-border bg-background pt-4">
            <input
              value={draft}
              onChange={(e) => setDraft(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
              placeholder="Balas di sini…"
              className="flex-1 rounded-lg border border-border bg-background px-4 py-3 outline-none focus:ring-2 focus:ring-ring"
            />
            <button
              onClick={sendMessage}
              disabled={loading || !draft.trim()}
              className="inline-flex items-center justify-center rounded-lg bg-primary px-4 text-primary-foreground transition hover:opacity-90 disabled:opacity-50"
              aria-label="Kirim"
            >
              <Send className="h-5 w-5" />
            </button>
          </div>
        </section>
      )}
    </main>
  );
}

function Bubble({ role, content }: Message) {
  const isUser = role === 'user';
  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}>
      <div
        className={`max-w-[85%] whitespace-pre-wrap rounded-2xl px-4 py-3 text-sm leading-relaxed ${
          isUser
            ? 'rounded-br-sm bg-primary text-primary-foreground'
            : 'rounded-bl-sm bg-secondary text-secondary-foreground'
        }`}
      >
        {content}
      </div>
    </div>
  );
}
