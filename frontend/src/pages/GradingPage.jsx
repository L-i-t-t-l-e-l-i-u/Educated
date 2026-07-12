import { useState } from 'react';
import useStore from '../stores/gradingStore';

/* ── Score color helper ──────────────────────────────────── */
const scoreInfo = (score, maxScore, confidence) => {
  if (confidence === 'uncertain' && score == null)
    return { bg: 'bg-slate-100', text: 'text-slate-500', border: 'border-slate-300', label: '存疑', icon: '?' };
  const pct = (score || 0) / maxScore;
  if (pct >= 1)   return { bg: 'bg-green-100', text: 'text-green-700', border: 'border-green-300', label: '满分', icon: '✓' };
  if (pct >= 0.7) return { bg: 'bg-emerald-50', text: 'text-emerald-700', border: 'border-emerald-200', label: '良好', icon: '◐' };
  if (pct >= 0.4) return { bg: 'bg-yellow-50', text: 'text-yellow-700', border: 'border-yellow-200', label: '过程分', icon: '◑' };
  if (pct > 0)    return { bg: 'bg-orange-100', text: 'text-orange-700', border: 'border-orange-200', label: '部分分', icon: '◔' };
  return { bg: 'bg-red-100', text: 'text-red-700', border: 'border-red-200', label: '零分', icon: '✗' };
};

export default function GradingPage() {
  const { students, questions, submissions, currentStudentIdx, setStudentIdx, submitReview, assignmentId } = useStore();
  const [expandedQ, setExpandedQ] = useState(null);

  const student = students[currentStudentIdx];
  if (!student) return <div className="text-slate-400 py-10 text-center">暂无学生数据</div>;

  const subs = submissions[student.id] || [];
  const subMap = {};
  subs.forEach(s => { subMap[s.question_id] = s; });

  // Student total
  let total = 0, maxTotal = 0, uncCount = 0;
  questions.forEach(q => {
    maxTotal += q.max_score;
    const s = subMap[q.id];
    if (!s) return;
    const conf = s.teacher_confidence_override || s.ai_confidence;
    if (conf === 'uncertain' && s.teacher_score == null) uncCount++;
    else total += (s.teacher_score != null ? s.teacher_score : (s.ai_score || 0));
  });
  const pct = maxTotal > 0 ? Math.round(total / maxTotal * 100) : 0;

  return (
    <div className="grid grid-cols-[220px_1fr] gap-5">
      {/* ── Student List ──────────────────────────────── */}
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <div className="px-4 py-3 border-b border-slate-100 text-sm font-semibold text-slate-600">学生列表</div>
        {students.map((st, i) => {
          const ss = submissions[st.id] || [];
          const sm = {};
          ss.forEach(s => { sm[s.question_id] = s; });
          let t = 0, mx = 0, unc = 0;
          questions.forEach(q => {
            mx += q.max_score;
            const s = sm[q.id];
            if (!s) return;
            const c = s.teacher_confidence_override || s.ai_confidence;
            if (c === 'uncertain' && s.teacher_score == null) unc++;
            else t += (s.teacher_score != null ? s.teacher_score : (s.ai_score || 0));
          });
          const p = mx > 0 ? Math.round(t / mx * 100) : 0;
          const active = i === currentStudentIdx;
          return (
            <div
              key={st.id}
              onClick={() => { setStudentIdx(i); setExpandedQ(null); }}
              className={`px-4 py-2.5 cursor-pointer border-b border-slate-50 flex justify-between items-center transition-colors
                ${active ? 'bg-indigo-50 border-l-[3px] border-l-indigo-600' : 'border-l-[3px] border-l-transparent hover:bg-slate-50'}`}
            >
              <span className={`text-sm ${active ? 'font-semibold text-indigo-900' : 'text-slate-600'}`}>{st.name}</span>
              <div className="flex items-center gap-1.5">
                <span className={`text-xs font-semibold ${p >= 70 ? 'text-green-600' : p >= 50 ? 'text-yellow-600' : 'text-red-600'}`}>{p}%</span>
                {unc > 0 && <span className="text-[10px] bg-slate-100 text-slate-500 px-1 rounded">{unc}?</span>}
              </div>
            </div>
          );
        })}
        <div className="px-4 py-3 bg-slate-50 border-t border-slate-200">
          <div className="text-[11px] text-slate-500 mb-1">全班统计（{students.length}人）</div>
          <div className="text-xs text-slate-600">平均得分率 <span className="font-semibold">{pct}%</span></div>
        </div>
      </div>

      {/* ── Grading Area ──────────────────────────────── */}
      <div className="flex flex-col gap-4">
        {/* Student header */}
        <div className="bg-white rounded-xl p-4 border border-slate-200 flex justify-between items-center">
          <div>
            <div className="text-base font-semibold text-slate-900">{student.name}</div>
            <div className="text-xs text-slate-400 mt-0.5">{questions.length}题 · 满分{maxTotal}分</div>
          </div>
          <div className="text-right">
            <div className={`text-2xl font-bold ${pct >= 70 ? 'text-green-600' : pct >= 50 ? 'text-yellow-600' : 'text-red-600'}`}>
              {total}<span className="text-sm text-slate-400">/{maxTotal}</span>
            </div>
            {uncCount > 0 && <div className="text-[11px] text-slate-500">{uncCount}题存疑未计分</div>}
          </div>
        </div>

        {/* Question cards */}
        {questions.map(q => {
          const sub = subMap[q.id];
          const score = sub ? (sub.teacher_score != null ? sub.teacher_score : sub.ai_score) : null;
          const conf = sub ? (sub.teacher_confidence_override || sub.ai_confidence) : 'uncertain';
          const si = scoreInfo(score, q.max_score, conf);
          const isExpanded = expandedQ === q.id;
          const aiSteps = sub?.ai_steps || [];
          const aiNote = sub?.ai_note || '';
          const suggestedTags = sub?.ai_suggested_tags || [];
          const teacherTags = sub?.teacher_tags || [];

          return (
            <div key={q.id} className={`bg-white rounded-xl border-2 ${si.border} overflow-hidden transition-all`}>
              {/* Collapsed header */}
              <div
                onClick={() => setExpandedQ(isExpanded ? null : q.id)}
                className="px-4 py-3 cursor-pointer flex items-center gap-3 hover:bg-slate-50/50 transition-colors"
              >
                <div className={`w-9 h-9 rounded-lg ${si.bg} flex items-center justify-center text-sm font-bold ${si.text} shrink-0`}>
                  {conf === 'uncertain' && score == null ? '?' : (score != null ? score : '?')}
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold text-slate-800">第{q.order}题</span>
                    <span className="text-xs text-slate-500">{q.title}</span>
                    <span className="text-[11px] text-slate-400">（满分{q.max_score}）</span>
                  </div>
                  {aiNote && !isExpanded && (
                    <div className="text-xs text-slate-400 mt-0.5 truncate max-w-lg">
                      {conf === 'uncertain' ? '⚠ ' : ''}{aiNote}
                    </div>
                  )}
                </div>
                <span className={`text-xs px-2.5 py-1 rounded-md font-medium ${si.bg} ${si.text}`}>
                  {conf === 'uncertain' && score == null ? '存疑' : `${score != null ? score : '?'}/${q.max_score}`}
                </span>
                <span className={`text-slate-300 transition-transform ${isExpanded ? 'rotate-180' : ''}`}>▾</span>
              </div>

              {/* Expanded detail */}
              {isExpanded && (
                <div className="px-4 pb-4 border-t border-slate-100">
                  {/* AI Steps */}
                  {aiSteps.length > 0 && (
                    <div className="mt-3">
                      <div className="text-xs font-medium text-slate-500 mb-2">AI 步骤分析</div>
                      <div className="space-y-1.5">
                        {aiSteps.map((step, si2) => (
                          <div key={si2} className="flex items-start gap-2">
                            <div className={`w-5 h-5 rounded-full flex items-center justify-center shrink-0 text-[10px] font-medium mt-0.5
                              ${step.correct ? 'bg-green-100 text-green-600' : 'bg-red-100 text-red-600'}`}>
                              {step.correct ? '✓' : '✗'}
                            </div>
                            <div className="flex-1">
                              <div className={`text-sm ${step.correct ? 'text-slate-700' : 'text-red-700'} font-mono`}>{step.text}</div>
                              {step.note && <div className="text-xs text-red-500 mt-0.5">⚠ {step.note}</div>}
                            </div>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* AI Note */}
                  <div className="mt-3 grid grid-cols-2 gap-4">
                    <div>
                      <div className="text-xs font-medium text-slate-500 mb-1.5">学生作答（OCR）</div>
                      <div className="bg-amber-50 border border-amber-200 rounded-lg p-3 font-hw text-base text-amber-900 min-h-[60px]">
                        {sub?.ocr_text || '（无作答内容）'}
                      </div>
                    </div>
                    <div>
                      <div className="text-xs font-medium text-slate-500 mb-1.5">AI 分析</div>
                      <div className={`rounded-lg p-3 text-sm min-h-[60px] border
                        ${conf === 'uncertain' ? 'bg-slate-50 border-slate-200 text-slate-600'
                          : score >= q.max_score ? 'bg-green-50 border-green-200 text-green-800'
                          : score > 0 ? 'bg-amber-50 border-amber-200 text-amber-900'
                          : 'bg-red-50 border-red-200 text-red-900'}`}>
                        {aiNote || '未检测到异常，作答结果与标准答案一致。'}
                      </div>
                    </div>
                  </div>

                  {/* ── Teacher Review Panel ──────────── */}
                  <TeacherPanel
                    question={q}
                    submission={sub}
                    suggestedTags={suggestedTags}
                    teacherTags={teacherTags}
                    onSubmit={submitReview}
                  />
                </div>
              )}
            </div>
          );
        })}

        {/* Navigation */}
        <div className="flex justify-between items-center">
          <button
            onClick={() => { if (currentStudentIdx > 0) { setStudentIdx(currentStudentIdx - 1); setExpandedQ(null); } }}
            disabled={currentStudentIdx === 0}
            className="px-5 py-2 rounded-lg border border-slate-200 bg-white text-slate-600 text-sm disabled:text-slate-300 disabled:cursor-default cursor-pointer"
          >← 上一位</button>
          <span className="text-sm text-slate-400">{currentStudentIdx + 1} / {students.length}</span>
          <button
            onClick={() => { if (currentStudentIdx < students.length - 1) { setStudentIdx(currentStudentIdx + 1); setExpandedQ(null); } }}
            disabled={currentStudentIdx === students.length - 1}
            className="px-5 py-2 rounded-lg border border-slate-200 bg-white text-slate-600 text-sm disabled:text-slate-300 disabled:cursor-default cursor-pointer"
          >下一位 →</button>
        </div>
      </div>
    </div>
  );
}

/* ── Teacher Review Panel (inline component) ─────────────── */
function TeacherPanel({ question, submission, suggestedTags, teacherTags, onSubmit }) {
  const [score, setScore] = useState(submission?.teacher_score ?? submission?.ai_score ?? '');
  const [uncertain, setUncertain] = useState(
    (submission?.teacher_confidence_override || submission?.ai_confidence) === 'uncertain' && submission?.teacher_score == null
  );
  const [selectedTags, setSelectedTags] = useState(teacherTags || []);
  const [note, setNote] = useState(submission?.teacher_note || '');
  const [saving, setSaving] = useState(false);

  if (!submission) return <div className="mt-3 text-sm text-slate-400">暂无提交记录</div>;

  const toggleTag = (tag) => {
    setSelectedTags(prev => prev.includes(tag) ? prev.filter(t => t !== tag) : [...prev, tag]);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      await onSubmit(submission.id, {
        score: uncertain ? null : (score !== '' ? Number(score) : null),
        confidence_override: uncertain ? 'uncertain' : null,
        tags: selectedTags,
        note,
      });
    } catch (e) { console.error(e); }
    setSaving(false);
  };

  const quickScores = [
    { label: `满分 ${question.max_score}`, value: question.max_score, cls: 'border-green-400 bg-green-50 text-green-700' },
    { label: `70% (${Math.round(question.max_score * 0.7)})`, value: Math.round(question.max_score * 0.7), cls: 'border-emerald-300 bg-emerald-50 text-emerald-700' },
    { label: `50% (${Math.round(question.max_score * 0.5)})`, value: Math.round(question.max_score * 0.5), cls: 'border-yellow-400 bg-yellow-50 text-yellow-700' },
    { label: '0 分', value: 0, cls: 'border-red-300 bg-red-50 text-red-700' },
  ];

  return (
    <div className="mt-3 p-3 bg-slate-50 rounded-lg border border-slate-200">
      <div className="text-xs font-semibold text-slate-500 mb-2">教师评分（满分 {question.max_score} 分）</div>

      {/* Quick score buttons */}
      <div className="flex gap-2 items-center flex-wrap mb-3">
        {quickScores.map(qs => (
          <button key={qs.label}
            onClick={() => { setScore(qs.value); setUncertain(false); }}
            className={`px-3 py-1.5 rounded-lg border-2 text-xs font-medium cursor-pointer transition-colors ${qs.cls}
              ${!uncertain && score === qs.value ? 'ring-2 ring-indigo-400' : ''}`}>
            {qs.label}
          </button>
        ))}
        <button
          onClick={() => setUncertain(true)}
          className={`px-3 py-1.5 rounded-lg border-2 text-xs font-medium cursor-pointer border-slate-300 bg-slate-100 text-slate-600
            ${uncertain ? 'ring-2 ring-indigo-400' : ''}`}>
          ? 存疑
        </button>
        <div className="flex items-center gap-1.5">
          <span className="text-xs text-slate-400">自定义：</span>
          <input type="number" min="0" max={question.max_score}
            value={uncertain ? '' : score}
            onChange={e => { setScore(e.target.value); setUncertain(false); }}
            className="w-14 text-sm border border-slate-200 rounded-md px-2 py-1.5 text-center outline-none focus:ring-1 focus:ring-indigo-300" />
        </div>
      </div>

      {/* Suggested tags */}
      {suggestedTags.length > 0 && (
        <div className="mb-3">
          <div className="text-[11px] text-slate-400 mb-1.5">AI推荐标签（点击选用）：</div>
          <div className="flex gap-1.5 flex-wrap">
            {suggestedTags.map(tag => (
              <button key={tag} onClick={() => toggleTag(tag)}
                className={`px-2.5 py-1 rounded-full text-xs cursor-pointer transition-all
                  ${selectedTags.includes(tag)
                    ? 'border border-indigo-400 bg-indigo-50 text-indigo-700 font-medium'
                    : 'border border-dashed border-purple-300 bg-purple-50 text-purple-600'}`}>
                {selectedTags.includes(tag) ? '✓ ' : ''}{tag}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Note + Save */}
      <div className="flex gap-2 items-end">
        <textarea
          placeholder="补充批注（可选）"
          value={note}
          onChange={e => setNote(e.target.value)}
          className="flex-1 text-sm border border-slate-200 rounded-lg px-3 py-2 resize-none min-h-[36px] outline-none focus:ring-1 focus:ring-indigo-300"
        />
        <button
          onClick={handleSave}
          disabled={saving}
          className="px-4 py-2 rounded-lg bg-indigo-600 text-white text-sm font-medium hover:bg-indigo-700 disabled:opacity-50 transition-colors shrink-0"
        >
          {saving ? '保存中...' : '确认评分'}
        </button>
      </div>

      {selectedTags.length > 0 && (
        <div className="mt-2 text-xs text-indigo-600 bg-indigo-50 rounded px-2 py-1">
          已选标签：{selectedTags.join('；')}
        </div>
      )}
    </div>
  );
}
