import { useState, useEffect } from 'react';
import useStore from '../stores/gradingStore';
import * as api from '../api/client';

const barColor = (pct) => {
  if (pct >= 100) return 'bg-green-500';
  if (pct >= 70) return 'bg-emerald-400';
  if (pct >= 40) return 'bg-yellow-400';
  if (pct > 0) return 'bg-orange-400';
  return 'bg-red-500';
};

export default function ReportPage() {
  const { assignmentId } = useStore();
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!assignmentId) return;
    api.getClassReport(assignmentId)
      .then(setReport)
      .catch(console.error)
      .finally(() => setLoading(false));
  }, [assignmentId]);

  if (loading) return <div className="text-slate-400 py-10 text-center">加载报告...</div>;
  if (!report) return <div className="text-red-500 py-10 text-center">报告加载失败</div>;

  return (
    <div className="flex flex-col gap-5">
      {/* Summary cards */}
      <div className="grid grid-cols-4 gap-4">
        {[
          { label: '参评人数', value: `${report.student_count}人`, color: 'text-slate-600' },
          { label: '平均得分率', value: `${report.class_avg_pct}%`, color: report.class_avg_pct >= 70 ? 'text-green-500' : 'text-red-500' },
          { label: '最高分', value: `${Math.max(...report.student_stats.map(s => s.pct))}%`, color: 'text-green-600' },
          { label: '总题次', value: report.student_stats.length * report.question_stats.length, color: 'text-slate-600' },
        ].map((c, i) => (
          <div key={i} className="bg-white rounded-xl p-4 border border-slate-200">
            <div className="text-slate-400 text-xs">{c.label}</div>
            <div className={`text-xl font-bold mt-1 ${c.color}`}>{c.value}</div>
          </div>
        ))}
      </div>

      {/* Per-question bar chart */}
      <div className="bg-white rounded-xl p-5 border border-slate-200">
        <h3 className="text-sm font-semibold text-slate-800 mb-4">各题平均得分率</h3>
        {report.question_stats.map(d => (
          <div key={d.question_id} className="flex items-center gap-3 mb-2.5">
            <div className="w-24 text-xs text-slate-500 shrink-0">第{d.question_id}题 · {d.max_score}分</div>
            <div className="flex-1 bg-slate-100 rounded h-5 overflow-hidden">
              <div className={`h-full rounded transition-all ${barColor(d.avg_pct)}`}
                style={{ width: `${Math.max(d.avg_pct, 2)}%` }} />
            </div>
            <div className={`w-16 text-xs text-right font-semibold ${barColor(d.avg_pct).replace('bg-', 'text-')}`}>{d.avg_pct}%</div>
            {d.uncertain > 0 && <div className="w-12 text-[11px] text-slate-400 text-right">{d.uncertain}存疑</div>}
          </div>
        ))}
      </div>

      {/* Per-student scores */}
      <div className="bg-white rounded-xl p-5 border border-slate-200">
        <h3 className="text-sm font-semibold text-slate-800 mb-3">学生个体得分</h3>
        <div className="grid grid-cols-4 gap-2">
          {report.student_stats.map(s => (
            <div key={s.student_id} className="p-3 rounded-lg bg-slate-50 border border-slate-100">
              <div className="flex justify-between items-center">
                <span className="text-sm font-medium text-slate-700">{s.name}</span>
                <span className={`text-sm font-bold ${s.pct >= 70 ? 'text-green-500' : s.pct >= 50 ? 'text-yellow-500' : 'text-red-500'}`}>{s.pct}%</span>
              </div>
              <div className="text-[11px] text-slate-400 mt-1">{s.total}/{s.max}分{s.uncertain > 0 ? ` · ${s.uncertain}题存疑` : ''}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Top error tags */}
      {report.top_error_tags.length > 0 && (
        <div className="bg-white rounded-xl p-5 border border-slate-200">
          <h3 className="text-sm font-semibold text-slate-800 mb-3">高频错因归纳</h3>
          {report.top_error_tags.filter(t => t.count > 0).map((t, i) => (
            <div key={t.name} className="flex items-start gap-2.5 py-2 border-b border-slate-50 last:border-0">
              <span className="bg-red-100 text-red-700 text-[11px] font-semibold px-2 py-0.5 rounded shrink-0">{t.count}次</span>
              <div>
                <div className="text-sm text-slate-800">{t.name}</div>
                <div className="text-[11px] text-slate-400">{t.source === 'ai_new' ? 'AI新增标签' : '基础标签'}</div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
