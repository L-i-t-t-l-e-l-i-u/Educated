import { create } from 'zustand';
import * as api from '../api/client';

const useStore = create((set, get) => ({
  // ── State ──────────────────────────────────────────────────
  assignmentId: null,
  assignment: null,
  questions: [],
  students: [],
  submissions: {},       // { [studentId]: [submission, ...] }
  tags: [],
  currentStudentIdx: 0,
  currentTab: 'grading',
  loading: false,
  grading: false,

  // ── Derived ────────────────────────────────────────────────
  currentStudent: () => {
    const { students, currentStudentIdx } = get();
    return students[currentStudentIdx] || null;
  },

  studentSubmissions: (studentId) => {
    return get().submissions[studentId] || [];
  },

  // ── Actions ────────────────────────────────────────────────
  setTab: (tab) => set({ currentTab: tab }),
  setStudentIdx: (idx) => set({ currentStudentIdx: idx }),

  loadAssignment: async (aid) => {
    set({ loading: true });
    try {
      const [assignment, questions, students, tags] = await Promise.all([
        api.getAssignment(aid),
        api.getQuestions(aid),
        api.getStudents(aid),
        api.getTags(aid),
      ]);
      // Load all submissions
      const subs = await api.getSubmissions(aid);
      const subMap = {};
      subs.forEach(s => {
        if (!subMap[s.student_id]) subMap[s.student_id] = [];
        subMap[s.student_id].push(s);
      });
      set({ assignment, questions, students, tags, submissions: subMap, assignmentId: aid, loading: false });
    } catch (e) {
      console.error('Failed to load assignment:', e);
      set({ loading: false });
    }
  },

  loadAllAssignments: async () => {
    const list = await api.getAssignments();
    if (list.length > 0 && !get().assignmentId) {
      await get().loadAssignment(list[0].id);
    }
    return list;
  },

  gradingProgress: null,

  runGrading: async () => {
    const aid = get().assignmentId;
    if (!aid) return;
    set({ grading: true, gradingProgress: null });

    // Kick off background grading (returns immediately)
    try {
      await api.gradeAssignment(aid);
    } catch (e) {
      if (e.response?.status === 409) {
        console.warn('Grading already in progress');
      } else {
        console.error('Failed to start grading:', e);
        set({ grading: false });
        return;
      }
    }

    // Poll progress every 500ms
    const pollInterval = setInterval(async () => {
      try {
        const p = await api.getGradingProgress(aid);
        set({ gradingProgress: p });

        if (!p.active) {
          clearInterval(pollInterval);
          // Reload submissions after grading completes
          const subs = await api.getSubmissions(aid);
          const subMap = {};
          subs.forEach(s => {
            if (!subMap[s.student_id]) subMap[s.student_id] = [];
            subMap[s.student_id].push(s);
          });
          set({ submissions: subMap, grading: false });
        }
      } catch (e) {
        console.error('Progress poll failed:', e);
      }
    }, 500);
  },

  submitReview: async (submissionId, data) => {
    const updated = await api.reviewSubmission(submissionId, data);
    // Update local state
    const { submissions } = get();
    const newSubs = { ...submissions };
    for (const sid of Object.keys(newSubs)) {
      newSubs[sid] = newSubs[sid].map(s => s.id === submissionId ? updated : s);
    }
    set({ submissions: newSubs });
    return updated;
  },

  refreshTags: async () => {
    const aid = get().assignmentId;
    if (!aid) return;
    const tags = await api.getTags(aid);
    set({ tags });
  },

  resetAll: async () => {
    const aid = get().assignmentId;
    if (!aid) return;
    try {
      await api.resetAssignment(aid);
      await get().loadAssignment(aid);
    } catch (e) {
      console.error('Reset failed:', e);
    }
  },
}));

export default useStore;
