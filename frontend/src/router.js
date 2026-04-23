import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    redirect: '/upload',
  },
  {
    path: '/upload',
    name: 'Upload',
    component: () => import('./views/UploadPage.vue'),
    meta: { title: '上传资料', icon: 'Upload' },
  },
  {
    path: '/chat',
    name: 'Chat',
    component: () => import('./views/ChatPage.vue'),
    meta: { title: '知识问答', icon: 'ChatDotRound' },
  },
  {
    path: '/generate',
    name: 'Generate',
    component: () => import('./views/GeneratePage.vue'),
    meta: { title: '生成试题', icon: 'Document' },
  },
  {
    path: '/exam',
    name: 'Exam',
    component: () => import('./views/ExamPage.vue'),
    meta: { title: '在线考试', icon: 'EditPen' },
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

export default router
export { routes }
