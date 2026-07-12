import { useState, useEffect } from 'react';
import useStore from '../stores/gradingStore';
import * as api from '../api/client';

export default function CommentsPage() {
  const { students, questions, submissions, currentStudentIdx, setStudentIdx, assignmentId } = useStore();
  const [draft, setDraft] = useState('');
  const [loading, setLoading] = useState(false);

  const student = students[currentStudentIdx];

  useEffect(() => {
    if (!student || !assignmentId) return;
    setLoading(true);
    api.generateComment(assignmentId, student.id)
      .then(r => setDraft(r.draft))
      .catch(() => setDraft('生成评语失败，请确保已对至少一道题进行评分。'))
      .finally(() => setLoading(false));
  }, [student?.id, assignmentId]);

  if (students.length === 0) return null;

  const subs = submissions[student?.id] || [];
  const subMap = {};
  subs.forEach(s => { subMap[s.question_id] = s; });

  let total = 0, maxTotal = 0, uncQs = [], lowQs = [];
  questions.forEach(q => {
    maxTotal += q.max_score;
    const s = subMap[q.id];
    if (!s) return;
    const score = s.teacher_score != null ? s.teacher_score : s.ai_score;
    const conf = s.teacher_confidence_override || s.ai_confidence;
    if (conf === 'uncertain' && s.teacher_score == null) { uncQs.push(q); return; }
    total += (score || 0);
    if (score != null && score < q.max_score * 0.5) {
      lowQs.push({ q, score, note: s.teacher_note || s.ai_note, tags: s.teacher_tags || [] });
    }
  });
  const pct = maxTotal > 0 ? Math.round(total / maxTotal * 100) : 0;

  const regenerate = async () => {
    if (!student) return;
    setLoading(true);
    try {
      const r = await api.generateComment(assignmentId, student.id);
      setDraft(r.draft);
    } catch { /* ignore */ }
    setLoading(false);
  };

  // Per-student score info for the selector
  const studentInfo = students.map((st, i) => {
    const ss = submissions[st.id] || [];
    const sm = {};
    ss.forEach(s => { sm[s.question_id] = s; });
    let t = 0, mx = 0, reviewed = 0;
    questions.forEach(q => {
      mx += q.max_score;
      const s = sm[q.id];
      if (!s) return;
      if (s.teacher_reviewed) { reviewed++; t += (s.teacher_score ?? 0); }
      else if (s.ai_score != null) t += s.ai_score;
    });
    return { name: st.name, idx: i, pct: mx > 0 ? Math.round(t / mx * 100) : 0, reviewed };
  });

  return (
    <div className="flex flex-col gap-5">
      {/* ── Student Selector ──────────────────────────────── */}
      <div className="bg-white rounded-xl p-3 border border-slate-200 flex items-center gap-2 flex-wrap">
        <span className="text-xs text-slate-500 shrink-0">选择学生：</span>
        {studentInfo.map((si, i) => (
          <button key={i} onClick={() => setStudentIdx(i)}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors cursor-pointer
              ${i === currentStudentIdx
                ? 'bg-indigo-600 text-white shadow-sm'
                : 'bg-slate-100 text-slate-600 hover:bg-slate-200'}`}>
            {si.name}
            <span className={`ml-1.5 ${i === currentStudentIdx ? 'text-indigo-200' : si.pct >= 70 ? 'text-green-600' : si.pct >= 50 ? 'text-yellow-600' : 'text-red-600'}`}>
              {si.pct > 0 ? `${si.pct}%` : ''}
            </span>
            {si.reviewed === 0 && si.pct === 0 && (
              <span className={`ml-1 text-[10px] ${i === currentStudentIdx ? 'text-indigo-200' : 'text-slate-400'}`}>未批改</span>
            )}
          </button>
        ))}
      </div>

      {/* ── Main content ──────────────────────────────────── */}
      {!student && <div className="text-slate-400 text-center py-10">请选择学生</div>}
      {student && (
        <div className="grid grid-cols-2 gap-5">
          {/* Left: summary */}
          <div className="flex flex-col gap-4">
            <div className="bg-white rounded-xl p-4 border border-slate-200">
              <div className="text-sm font-semibold text-slate-600 mb-3">批改结果摘要</div>
              <div className={`text-xl font-bold mb-2 ${pct >= 70 ? 'text-green-600' : 'text-red-600'}`}>
                {total}/{maxTotal} <span className="text-sm text-slate-400">({pct}%)</span>
              </div>
              {lowQs.length > 0 && (
                <div className="mb-2">
                  <div className="text-xs text-slate-500 mb-1">低分题目：</div>
                  {lowQs.map(({ q, score, note, tags }) => (
                    <div key={q.id} className="text-xs text-red-700 py-1 border-b border-red-50">
                      第{q.order}题 · {q.title}（{score}/{q.max_score}分）
                      {(tags.length > 0 || note) && <span className="text-slate-500"> — {tags.length > 0 ? tags.join('；') : note}</span>}
                    </div>
                  ))}
                </div>
              )}
              {uncQs.length > 0 && <div className="text-xs text-slate-500">存疑题：第{uncQs.map(q => q.order).join('、')}题</div>}
            </div>
            <div className="bg-amber-50 rounded-xl p-4 border border-amber-200">
              <div className="text-xs font-medium text-amber-800 mb-1">💡 教师决策门</div>
              <div className="text-xs text-amber-700">评语草稿由AI根据您的评分和批注自动生成。您可以自由编辑，确保评语体现您的教学判断。</div>
            </div>
          </div>

          {/* Right: comment editor */}
          <div className="flex flex-col gap-3">
            <div className="flex justify-between items-center">
              <h3 className="text-sm font-semibold text-slate-800">{student.name} 的评语</h3>
              <button onClick={regenerate} disabled={loading}
                className="text-xs bg-indigo-50 text-indigo-600 border border-indigo-200 rounded-md px-2.5 py-1 cursor-pointer hover:bg-indigo-100 disabled:opacity-50">
                {loading ? '生成中...' : '重新生成'}
              </button>
            </div>
            <textarea
              value={draft}
              onChange={e => setDraft(e.target.value)}
              className="flex-1 text-sm leading-7 border border-slate-200 rounded-xl p-4 resize-none outline-none min-h-[280px] focus:ring-1 focus:ring-indigo-300"
            />
            <div className="flex gap-2 justify-end">
              <button className="px-5 py-2 rounded-lg border border-slate-200 bg-white text-slate-600 text-sm cursor-pointer">保存草稿</button>
              <button className="px-5 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium cursor-pointer hover:bg-indigo-700">发送给学生</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
