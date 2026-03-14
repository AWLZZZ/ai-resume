<script setup lang="ts">
import { ref, computed, onMounted, nextTick } from 'vue'
import { Upload, FileText, Download, Loader2, Sparkles, File, X, History, ChevronRight, LogOut, User } from 'lucide-vue-next'
import MarkdownIt from 'markdown-it'
import DOMPurify from 'dompurify'
import { supabase } from './lib/supabase'
import Login from './components/Login.vue'

const md = new MarkdownIt()
const file = ref<File | null>(null)
const jd = ref('')
const loading = ref(false)
const progress = ref(0)
const result = ref('')
const fileInput = ref<HTMLInputElement | null>(null)

// Auth state
const user = ref<any>(null)

// History state
const showHistory = ref(false)
const historyList = ref<any[]>([])
const loadingHistory = ref(false)

const triggerFile = () => fileInput.value?.click()

const handleFile = (e: Event) => {
  const target = e.target as HTMLInputElement
  if (target.files && target.files[0]) {
    file.value = target.files[0]
  }
}

const removeFile = () => {
  file.value = null
  if (fileInput.value) fileInput.value.value = ''
}

const renderedMarkdown = computed(() => {
  return DOMPurify.sanitize(md.render(result.value))
})

const fetchHistory = async () => {
  if (!user.value) return
  loadingHistory.value = true
  try {
    const response = await fetch(`http://127.0.0.1:8000/history?user_id=${user.value.id}`)
    if (!response.ok) throw new Error('无法获取历史记录')
    historyList.value = await response.json()
  } catch (err: any) {
    console.error('Fetch history error:', err.message)
  } finally {
    loadingHistory.value = false
  }
}

const handleLogout = async () => {
  try {
    // 立即清除本地 UI 状态
    user.value = null
    showHistory.value = false
    result.value = ''
    file.value = null
    
    // 执行登出并回滚到主页
    await supabase.auth.signOut()
    window.location.href = '/'
  } catch (err) {
    window.location.href = '/'
  }
}

const selectHistory = (item: any) => {
  result.value = item.polished_content
  showHistory.value = false
}

const optimize = async () => {
  if (!file.value) return alert('请先上传简历')
  if (!user.value) return alert('请先登录')
  
  loading.value = true
  result.value = ''
  progress.value = 5
  
  const formData = new FormData()
  formData.append('file', file.value)
  formData.append('jd', jd.value)
  formData.append('user_id', user.value.id)
  
  try {
    const response = await fetch('http://127.0.0.1:8000/optimize', {
      method: 'POST',
      body: formData
    })
    
    if (!response.ok) throw new Error('优化失败')
    
    const reader = response.body?.getReader()
    const decoder = new TextDecoder()
    if (!reader) throw new Error('无法读取响应流')
    
    progress.value = 20
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      const chunk = decoder.decode(value)
      result.value += chunk
      if (progress.value < 90) progress.value += 1
    }
    
    progress.value = 100
    setTimeout(() => {
      loading.value = false
      progress.value = 0
      fetchHistory() // 优化完成后自动刷新历史
    }, 800)

  } catch (err: any) {
    alert('优化出错: ' + err.message)
    progress.value = 0
    loading.value = false
  }
}

const printPDF = () => {
  const source = document.getElementById('resume-result')
  if (!source) return
  
  // 移除旧的打印容器
  let oldContainer = document.getElementById('print-container')
  if (oldContainer) oldContainer.remove()
  
  // 创建新的打印容器
  const printContainer = document.createElement('div')
  printContainer.id = 'print-container'
  printContainer.innerHTML = source.innerHTML
  document.body.appendChild(printContainer)
  
  window.print()
}

onMounted(async () => {
  // 获取当前会话
  const { data: { session } } = await supabase.auth.getSession()
  user.value = session?.user ?? null
  if (user.value) fetchHistory()

  // 监听登录状态变化
  supabase.auth.onAuthStateChange((_event, session) => {
    const newUser = session?.user ?? null
    // 只有当用户真正改变时才刷新
    if (newUser?.id !== user.value?.id) {
      user.value = newUser
      if (user.value) {
        fetchHistory()
      } else {
        historyList.value = []
        showHistory.value = false
      }
    }
  })
})
</script>

<template>
  <div class="min-h-screen bg-slate-50 p-4 md:p-8 lg:p-12 text-slate-900">
    <div class="max-w-7xl mx-auto space-y-8">
      <!-- Header -->
      <header class="flex flex-col md:flex-row items-center justify-between gap-6 pt-4 pb-4 border-b border-slate-200">
        <div class="text-left">
          <h1 class="text-4xl font-extrabold tracking-tight bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
            简历优化器 <span class="text-sm font-normal text-slate-400 align-middle ml-2">v2.5</span>
          </h1>
        </div>

        <div class="flex items-center gap-4" v-if="user">
          <div class="flex items-center gap-3 px-4 py-2 bg-slate-100 rounded-xl border border-slate-200 shadow-sm">
            <div class="w-8 h-8 bg-blue-600 rounded-lg flex items-center justify-center text-white">
              <User class="w-4 h-4" />
            </div>
            <div class="flex flex-col">
              <span class="text-[10px] font-bold text-slate-500 uppercase tracking-tighter">当前账户</span>
              <span class="text-sm font-medium text-slate-900 truncate max-w-[150px]">{{ user.email }}</span>
            </div>
          </div>
          
          <button 
            @click="showHistory = !showHistory"
            class="flex items-center gap-2 px-4 py-2 rounded-lg bg-white border border-slate-200 hover:bg-slate-50 transition-all shadow-sm font-medium text-sm active:scale-95"
          >
            <History class="w-4 h-4 text-slate-500" />
            {{ showHistory ? '返回编辑' : '查看历史' }}
          </button>

          <button 
            @click="handleLogout"
            class="p-2.5 rounded-lg bg-white border border-slate-200 hover:bg-red-50 hover:text-red-600 hover:border-red-100 transition-all shadow-sm active:scale-95"
            title="登出账户"
          >
            <LogOut class="w-4 h-4" />
          </button>
        </div>
      </header>

      <!-- Main Layout -->
      <div v-if="!user" class="py-12 animate-in fade-in zoom-in-95 duration-500">
        <Login />
      </div>

      <div v-else class="animate-in fade-in slide-in-from-bottom-4 duration-500">
        <!-- Editor View -->
        <div v-if="!showHistory" class="space-y-8">
          <!-- Progress Bar -->
          <div v-if="loading" class="max-w-xl mx-auto mb-8">
            <div class="h-1.5 w-full bg-slate-200 rounded-full overflow-hidden shadow-inner">
              <div class="h-full bg-blue-600 transition-all duration-300 shadow-[0_0_10px_rgba(37,99,235,0.5)]" :style="{ width: progress + '%' }"></div>
            </div>
            <p class="text-[10px] text-slate-400 mt-2 text-center font-bold tracking-[0.2em] uppercase">AI 正在全力优化中... {{ progress }}%</p>
          </div>

          <main class="grid grid-cols-1 lg:grid-cols-3 gap-8 items-stretch h-[calc(100vh-280px)] min-h-[600px]">
             <!-- Step 1: Upload -->
            <div class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200 flex flex-col space-y-4 hover:shadow-md transition-shadow">
              <div class="flex items-center gap-2 font-bold text-lg text-slate-700">
                <div class="w-8 h-8 rounded-lg bg-blue-50 flex items-center justify-center text-blue-600">
                  <Upload class="w-5 h-5" />
                </div>
                1. 上传简历
              </div>
              <div v-if="!file" @click="triggerFile" class="flex-1 border-2 border-dashed border-slate-200 bg-slate-50/50 rounded-xl flex flex-col items-center justify-center p-8 cursor-pointer hover:border-blue-400 hover:bg-blue-50/30 transition-all group">
                <Upload class="w-12 h-12 text-slate-300 group-hover:text-blue-400 mb-4 transition-all group-hover:-translate-y-1" />
                <span class="text-slate-400 group-hover:text-blue-600 font-bold text-sm text-center px-4">支持 .docx 或 简历截图 (.png/.jpg)</span>
                <input type="file" ref="fileInput" class="hidden" @change="handleFile" accept=".docx,.png,.jpg,.jpeg" />
              </div>
              <div v-else class="flex-1 border border-blue-100 bg-blue-50/20 rounded-xl flex flex-col items-center justify-center p-6 relative animate-in zoom-in-95">
                <button @click="removeFile" class="absolute top-4 right-4 p-1.5 bg-white shadow-sm border border-slate-100 hover:bg-red-50 rounded-full text-slate-400 hover:text-red-500 transition-colors">
                  <X class="w-4 h-4" />
                </button>
                <div class="w-16 h-16 bg-blue-600 rounded-2xl flex items-center justify-center shadow-lg shadow-blue-200 mb-4">
                  <File class="w-8 h-8 text-white" />
                </div>
                <span class="font-bold text-slate-700 truncate max-w-full text-center px-4">{{ file.name }}</span>
                <span class="text-xs text-slate-400 mt-2">文件已就绪</span>
              </div>
            </div>

            <!-- Step 2: JD -->
            <div class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200 flex flex-col space-y-4 hover:shadow-md transition-shadow">
              <div class="flex items-center gap-2 font-bold text-lg text-slate-700">
                <div class="w-8 h-8 rounded-lg bg-indigo-50 flex items-center justify-center text-indigo-600">
                  <FileText class="w-5 h-5" />
                </div>
                2. 目标岗位描述
              </div>
              <div class="flex-1 flex flex-col">
                <textarea 
                  v-model="jd"
                  class="flex-1 w-full p-4 rounded-xl border border-slate-200 focus:ring-2 focus:ring-blue-500 focus:border-transparent outline-none resize-none text-sm bg-slate-50/30 placeholder:text-slate-300 transition-all"
                  placeholder="把你想投递的岗位 JD 粘贴在这里，AI 会根据岗位要求精准匹配..."
                ></textarea>
              </div>
              <button 
                @click="optimize"
                :disabled="loading || !file"
                class="w-full py-4 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-200 disabled:text-slate-400 text-white font-bold rounded-xl transition-all shadow-lg shadow-blue-100 flex items-center justify-center gap-3 active:scale-95"
              >
                <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
                <Sparkles v-else class="w-5 h-5" />
                {{ loading ? '超级大脑加速中...' : '开始优化简历' }}
              </button>
            </div>

            <!-- Step 3: Result -->
            <div class="bg-white rounded-2xl p-6 shadow-sm border border-slate-200 flex flex-col space-y-4 overflow-hidden hover:shadow-md transition-shadow">
              <div class="flex items-center gap-2 font-bold text-lg text-slate-700">
                <div class="w-8 h-8 rounded-lg bg-amber-50 flex items-center justify-center text-amber-600">
                  <Sparkles class="w-5 h-5" />
                </div>
                3. 预览与下载
              </div>
              <div v-if="result" class="flex-1 flex flex-col overflow-hidden animate-in fade-in slide-in-from-right-4">
                <div class="flex-1 overflow-y-auto border border-slate-100 rounded-xl p-6 bg-slate-50 shadow-inner prose prose-sm prose-slate max-w-none prose-headings:text-slate-900 prose-strong:text-slate-800 scrollbar-thin scrollbar-thumb-slate-200" id="resume-result" v-html="renderedMarkdown">
                </div>
                <button @click="printPDF" class="mt-4 w-full py-4 bg-slate-900 hover:bg-black text-white font-bold rounded-xl flex items-center justify-center gap-2 transition-all shadow-lg active:scale-95">
                  <Download class="w-5 h-5" />
                  保存为 PDF / 打印
                </button>
              </div>
              <div v-else class="flex-1 flex flex-col items-center justify-center text-slate-200 gap-4">
                <div class="w-24 h-24 rounded-full bg-slate-50 flex items-center justify-center border border-slate-100 shadow-sm">
                  <Sparkles class="w-12 h-12" />
                </div>
                <div class="text-center">
                  <p class="text-sm font-bold text-slate-300 uppercase tracking-widest">等待召唤</p>
                  <p class="text-xs text-slate-400 mt-1">优化后的简历将呈现在这里</p>
                </div>
              </div>
            </div>
          </main>
        </div>

        <!-- History View -->
        <div v-else class="bg-white rounded-3xl p-8 shadow-xl border border-slate-200 min-h-[600px] animate-in fade-in zoom-in-95 duration-500">
          <div class="flex items-center justify-between mb-8 pb-4 border-b border-slate-100">
            <h2 class="text-2xl font-bold flex items-center gap-3 text-slate-800">
              <History class="w-6 h-6 text-blue-600" />
              历史优化记录
            </h2>
            <div class="flex items-center gap-4">
              <span class="text-xs font-bold text-slate-400 bg-slate-50 px-3 py-1.5 rounded-full border border-slate-100">
                {{ historyList.length }} 份存档
              </span>
              <button @click="fetchHistory" class="p-2 text-slate-400 hover:text-blue-600 transition-colors">
                <Loader2 v-if="loadingHistory" class="w-4 h-4 animate-spin" />
                <History v-else class="w-4 h-4" />
              </button>
            </div>
          </div>

          <div v-if="loadingHistory" class="flex flex-col items-center justify-center py-32">
            <div class="relative w-16 h-16">
              <div class="absolute inset-0 rounded-full border-4 border-blue-50 border-t-blue-600 animate-spin"></div>
            </div>
            <p class="text-slate-400 font-medium text-sm mt-6">正在同步您的云端简历数据...</p>
          </div>

          <div v-else-if="historyList.length === 0" class="flex flex-col items-center justify-center py-32 bg-slate-50/50 rounded-3xl border-2 border-dashed border-slate-200">
            <History class="w-20 h-20 text-slate-200 mb-6" />
            <p class="text-slate-500 font-bold mb-2">简历列表空空如也</p>
            <p class="text-slate-400 text-sm">尝试上传一份简历，开启您的职业新篇章！</p>
            <button @click="showHistory = false" class="mt-8 text-blue-600 font-bold text-sm hover:underline">立即前往优化</button>
          </div>

          <div v-else class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <div 
              v-for="item in historyList" 
              :key="item.id"
              @click="selectHistory(item)"
              class="group bg-white border border-slate-200 rounded-2xl p-6 hover:border-blue-400 hover:shadow-xl hover:shadow-blue-50 transition-all cursor-pointer relative"
            >
              <div class="flex flex-col h-full space-y-4">
                <div class="flex items-start justify-between">
                  <div class="w-12 h-12 rounded-xl bg-blue-50 flex items-center justify-center group-hover:bg-blue-600 group-hover:shadow-lg group-hover:shadow-blue-200 transition-all">
                    <FileText class="w-6 h-6 text-blue-600 group-hover:text-white transition-colors" />
                  </div>
                  <span class="text-[10px] bg-slate-100 text-slate-500 px-2.5 py-1 rounded-lg font-bold">
                    {{ new Date(item.created_at).toLocaleDateString() }}
                  </span>
                </div>
                <div class="flex-1">
                  <p class="text-sm text-slate-500 line-clamp-3 leading-relaxed">
                    "{{ item.polished_content.substring(0, 100) }}..."
                  </p>
                </div>
                <div class="flex items-center justify-between pt-4 border-t border-slate-50">
                  <span class="text-xs font-bold text-blue-600 opacity-0 group-hover:opacity-100 transition-opacity">查看此版本</span>
                  <ChevronRight class="w-5 h-5 text-slate-300 group-hover:text-blue-600 group-hover:translate-x-1 transition-all" />
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.prose :deep(h1) { margin-top: 1.5rem; margin-bottom: 1rem; font-size: 1.875rem; font-weight: 800; color: #1e293b; }
.prose :deep(h2) { margin-top: 1.5rem; margin-bottom: 0.75rem; border-bottom: 1.5px solid #f1f5f9; padding-bottom: 0.5rem; font-size: 1.5rem; font-weight: 700; color: #1e293b; }
.prose :deep(h3) { margin-top: 1.25rem; margin-bottom: 0.5rem; font-size: 1.25rem; font-weight: 600; color: #334155; }
.prose :deep(p) { margin-bottom: 1rem; line-height: 1.75; color: #475569; }
.prose :deep(ul) { list-style-type: disc; padding-left: 1.5rem; margin-bottom: 1rem; }
.prose :deep(li) { margin-bottom: 0.25rem; }
.prose :deep(strong) { color: #0f172a; font-weight: 600; }

/* Custom Scrollbar */
.scrollbar-thin::-webkit-scrollbar { width: 6px; }
.scrollbar-thin::-webkit-scrollbar-track { background: transparent; }
.scrollbar-thin::-webkit-scrollbar-thumb { background: #e2e8f0; border-radius: 10px; }
.scrollbar-thin::-webkit-scrollbar-thumb:hover { background: #cbd5e1; }
</style>
