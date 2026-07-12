import axios from 'axios';

const api = axios.create({ baseURL: '/api' });

// ── Assignments ────────────────────────────────────────────
export const getAssignments = () => api.get('/assignments').then(r => r.data);
export const getAssignment = (id) => api.get(`/assignments/${id}`).then(r => r.data);

// ── Questions ──────────────────────────────────────────────
export const getQuestions = (aid) => api.get(`/assignments/${aid}/questions`).then(r => r.data);

// ── Students ───────────────────────────────────────────────
export const getStudents = (aid) => api.get(`/assignments/${aid}/students`).then(r => r.data);

// ── Submissions ────────────────────────────────────────────
export const getSubmissions = (aid, studentId) =>
  api.get(`/assignments/${aid}/submissions`, { params: studentId ? { student_id: studentId } : {} })
    .then(r => r.data);

export const getSubmission = (sid) => api.get(`/submissions/${sid}`).then(r => r.data);

export const reviewSubmission = (sid, data) =>
  api.post(`/submissions/${sid}/review`, data).then(r => r.data);

// ── Grading ────────────────────────────────────────────────
export const gradeAssignment = (aid) => api.post(`/assignments/${aid}/grade`).then(r => r.data);
export const getGradingProgress = (aid) => api.get(`/assignments/${aid}/grading-progress`).then(r => r.data);
export const resetAssignment = (aid) => api.post(`/assignments/${aid}/reset`).then(r => r.data);

// ── Comments ───────────────────────────────────────────────
export const generateComment = (aid, studentId) =>
  api.post(`/assignments/${aid}/comments`, { student_id: studentId }).then(r => r.data);

// ── Prep ───────────────────────────────────────────────────
export const getPrepAnalytics = (aid) => api.get(`/assignments/${aid}/prep`).then(r => r.data);

// ── Report ─────────────────────────────────────────────────
export const getClassReport = (aid) => api.get(`/assignments/${aid}/report`).then(r => r.data);

// ── Tags ───────────────────────────────────────────────────
export const getTags = (aid) => api.get(`/assignments/${aid}/tags`).then(r => r.data);
export const createTag = (aid, name, source = 'base') =>
  api.post(`/assignments/${aid}/tags`, null, { params: { name, source } }).then(r => r.data);
export const updateTag = (tid, data) => api.put(`/tags/${tid}`, data).then(r => r.data);
export const mergeTags = (keepId, mergeIds) =>
  api.post('/tags/merge', { keep_id: keepId, merge_ids: mergeIds }).then(r => r.data);
export const deleteTag = (tid) => api.delete(`/tags/${tid}`).then(r => r.data);

export default api;
