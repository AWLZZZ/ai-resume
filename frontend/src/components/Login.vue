<script setup lang="ts">
import { ref } from 'vue'
import { supabase } from '../lib/supabase'
import { Loader2, Sparkles, Mail, Lock, UserPlus, LogIn } from 'lucide-vue-next'

const email = ref('')
const password = ref('')
const loading = ref(false)
const isRegister = ref(false)
const message = ref('')

const handleLogin = async () => {
  loading.value = true
  message.value = ''
  try {
    const { error } = await supabase.auth.signInWithPassword({
      email: email.value,
      password: password.value,
    })
    if (error) throw error
  } catch (err: any) {
    message.value = err.message
  } finally {
    loading.value = false
  }
}

const handleRegister = async () => {
  loading.value = true
  message.value = ''
  try {
    const { error } = await supabase.auth.signUp({
      email: email.value,
      password: password.value,
    })
    if (error) throw error
    message.value = '注册成功！请查收邮件确认账号。'
  } catch (err: any) {
    message.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="flex flex-col items-center justify-center min-h-[60vh] p-4">
    <div class="w-full max-w-md bg-white rounded-3xl shadow-xl border border-slate-100 overflow-hidden">
      <!-- Top banner -->
      <div class="bg-gradient-to-r from-blue-600 to-indigo-600 p-8 text-center text-white relative">
        <Sparkles class="absolute top-4 right-4 w-6 h-6 opacity-40 animate-pulse" />
        <div class="w-16 h-16 bg-white/20 rounded-2xl flex items-center justify-center mx-auto mb-4 backdrop-blur-md border border-white/30">
          <LogIn v-if="!isRegister" class="w-8 h-8 text-white" />
          <UserPlus v-else class="w-8 h-8 text-white" />
        </div>
        <h2 class="text-2xl font-bold">{{ isRegister ? '创建新账户' : '欢迎回来' }}</h2>
        <p class="text-white/70 text-sm mt-1">
          {{ isRegister ? '加入我们，开启简历优化之旅' : '登录后即可管理您的优化历史' }}
        </p>
      </div>

      <!-- Form logic -->
      <form @submit.prevent="isRegister ? handleRegister() : handleLogin()" class="p-8 space-y-6">
        <div v-if="message" :class="[
          'p-3 rounded-lg text-sm font-medium text-center',
          message.includes('成功') ? 'bg-green-50 text-green-600 border border-green-100' : 'bg-red-50 text-red-600 border border-red-100'
        ]">
          {{ message }}
        </div>

        <div class="space-y-4">
          <div class="relative group">
            <Mail class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400 group-focus-within:text-blue-500 transition-colors" />
            <input 
              v-model="email"
              type="email" 
              required
              placeholder="电子邮箱地址"
              class="w-full pl-12 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all text-sm"
            />
          </div>

          <div class="relative group">
            <Lock class="absolute left-4 top-1/2 -translate-y-1/2 w-5 h-5 text-slate-400 group-focus-within:text-blue-500 transition-colors" />
            <input 
              v-model="password"
              type="password" 
              required
              placeholder="密码"
              class="w-full pl-12 pr-4 py-3.5 bg-slate-50 border border-slate-200 rounded-xl outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent transition-all text-sm"
            />
          </div>
        </div>

        <button 
          type="submit"
          :disabled="loading"
          class="w-full py-4 bg-blue-600 hover:bg-blue-700 disabled:bg-slate-300 text-white font-bold rounded-xl transition-all shadow-lg shadow-blue-100 flex items-center justify-center gap-2"
        >
          <Loader2 v-if="loading" class="w-5 h-5 animate-spin" />
          {{ loading ? '处理中...' : (isRegister ? '立即注册' : '安全登录') }}
        </button>

        <div class="pt-4 text-center">
          <p class="text-sm text-slate-500">
            {{ isRegister ? '已有账户？' : '还没有账户？' }}
            <button 
              type="button"
              @click="isRegister = !isRegister"
              class="text-blue-600 font-bold hover:underline ml-1"
            >
              {{ isRegister ? '点此登录' : '立即注册' }}
            </button>
          </p>
        </div>
      </form>
    </div>
  </div>
</template>
