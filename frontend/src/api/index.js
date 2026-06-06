import axios from "axios";
const api = axios.create({ baseURL: "/api", timeout: 60000, headers: { "Content-Type": "application/json" } });
export default api;

export const getMarket = () => api.get("/market");
export const listNodes = (tier = null) => api.get("/nodes", { params: tier ? { tier } : {} });
export const registerNode = (data) => api.post("/node/register", data);
export const quoteJob = (data) => api.post("/job/quote", data);
export const submitJob = (data) => api.post("/job/submit", data);
export const planJob = (prompt) => api.post("/job/plan", { prompt });
export const verifyJob = (id) => api.get(`/job/${id}/verify`);
export const earnings = (operator) => api.get(`/earnings/${operator}`);
export const accrueMining = () => api.post("/mining/accrue", {});
