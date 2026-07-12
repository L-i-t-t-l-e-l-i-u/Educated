import { useState, useEffect } from 'react';
import useStore from '../stores/gradingStore';
import * as api from '../api/client';

export default function PrepPage() {
  const { assignmentId } = useStore();
  const [analytics, setAnalytics] = useState([]);
  const [lessonPlan, setLessonPlan] = useState([]);
  const [notes, setNotes] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!assignmentId) return;
    api.getPrepAnalytics(assignmentId)
      .then(data => {
        setAnalytics(data);
        // Auto-select top 3 worst questions
        setLessonPlan(data.filter(d => d.avg_pct < 90).slice(0, 3).map(d => d.question_id));
      })
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [assignmentId]);

  if (loading) return <div className="text-slate-400 py-10 text-center">加载讲评数据...</div>;

  const problems = analytics.filter(a => a.avg_pct < 90);
  const inPlan = problems.filter(p => lessonPlan.includes(p.question_id));
  const available = problems.filter(p => !lessonPlan.includes(p.question_id));

  const moveQ = (idx, dir) => {
    const ni = idx + dir;
    if (ni < 0 || ni >= lessonPlan.length) return;
    const nl = [...lessonPlan];
    [nl[idx], nl[ni]] = [nl[ni], nl[idx]];
    setLessonPlan(nl);
  };

  return (
    <div className="grid grid-cols-[3fr_2fr] gap-5">
      {/* Left: lesson plan */}
      <div className="flex flex-col gap-3">
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-xl p-3.5 border border-blue-200 flex gap-2.5 items-start">
          <span className="text-lg">🤖</span>
          <div className="text-sm text-blue-800">基于全班批改结果（含过程分），已为您整理讲评建议。请根据您的教学判断调整。</div>
        </div>

        {lessonPlan.map((qId, idx) => {
          const cp = problems.find(p => p.question_id === qId);
          if (!cp) return null;
          return (
            <div key={qId} className="bg-white rounded-xl p-4 border border-slate-200">
              <div className="flex gap-3">
                <div className="flex flex-col items-center gap-0.5 shrink-0">
                  <div className="w-6 h-6 rounded-md bg-blue-100 text-blue-700 text-xs font-bold flex items-center justify-center">{idx + 1}</div>
                  <button onClick={() => moveQ(idx, -1)} disabled={idx === 0}
                    className="text-slate-300 hover:text-slate-500 text-[11px] disabled:opacity-30 cursor-pointer">▲</button>
                  <button onClick={() => moveQ(idx, 1)} disabled={idx === lessonPlan.length - 1}
                    className="text-slate-300 hover:text-slate-500 text-[11px] disabled:opacity-30 cursor-pointer">▼</button>
                </div>
                <div className="flex-1">
                  <div className="flex items-center gap-2 mb-1">
                    <span className="font-medium text-sm">{cp.title}</span>
                    <span className="text-[11px] bg-red-100 text-red-700 px-1.5 py-0.5 rounded">平均得分率 {cp.avg_pct}%</span>
                  </div>
                  {cp.low_students.length > 0 && (
                    <div className="text-xs text-slate-500 mb-1">低分学生：{cp.low_students.join('、')}</div>
                  )}
                  {cp.error_tags.length > 0 && (
                    <div className="flex gap-1 flex-wrap mb-2">
                      {cp.error_tags.slice(0, 4).map(et => (
                        <span key={et.tag} className="text-[11px] bg-orange-50 text-orange-700 border border-orange-200 px-1.5 py-0.5 rounded">
                          {et.tag} ({et.count})
                        </span>
                      ))}
                    </div>
                  )}
                  <textarea placeholder="添加讲解备注..." value={notes[qId] || ''}
                    onChange={e => setNotes({ ...notes, [qId]: e.target.value })}
                    className="w-full text-xs border border-slate-200 rounded-md px-2.5 py-1.5 resize-none min-h-[32px] outline-none focus:ring-1 focus:ring-indigo-300" />
                </div>
                <button onClick={() => setLessonPlan(lessonPlan.filter(x => x !== qId))}
                  className="text-slate-300 hover:text-red-400 text-lg cursor-pointer leading-none">×</button>
              </div>
            </div>
          );
        })}

        <button className="w-full bg-indigo-600 text-white rounded-xl py-3 font-medium text-sm cursor-pointer hover:bg-indigo-700 transition-colors">
          确认讲评计划 → 推送至希沃白板5
        </button>
      </div>

      {/* Right: available questions */}
      <div className="flex flex-col gap-3">
        <h3 className="text-sm font-semibold text-slate-800">其他需关注题目</h3>
        {available.map(cp => (
          <div key={cp.question_id} className="bg-slate-50 rounded-xl p-3 border border-slate-200">
            <div className="flex justify-between mb-1">
              <span className="text-sm font-medium">{cp.title}</span>
              <span className="text-xs text-red-500">得分率{cp.avg_pct}%</span>
            </div>
            <button onClick={() => setLessonPlan([...lessonPlan, cp.question_id])}
              className="w-full text-xs bg-white border border-slate-200 text-slate-600 rounded-md py-1.5 cursor-pointer hover:bg-slate-100 mt-1">
              + 加入讲评
            </button>
          </div>
        ))}
        <div className="bg-amber-50 rounded-xl p-3 border border-amber-200 mt-2">
          <div className="text-xs font-medium text-amber-800 mb-1">💡 教师决策门</div>
          <div className="text-xs text-amber-700">讲哪些、怎么讲、按什么顺序，由您决定。AI只负责整理数据。</div>
        </div>
      </div>
    </div>
  );
}
