import { createRouter, createWebHistory } from "vue-router";
import Market from "@/views/Market.vue";
import Rent from "@/views/Rent.vue";
import Provide from "@/views/Provide.vue";

export default createRouter({
  history: createWebHistory(),
  routes: [
    { path: "/", name: "Market", component: Market },
    { path: "/rent", name: "Rent", component: Rent },
    { path: "/provide", name: "Provide", component: Provide },
  ],
});
