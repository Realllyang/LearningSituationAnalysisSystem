import { createStore } from 'vuex'

export default createStore({
  state: {
    user: null,
    uploadedFile: null,
    analysisData: null,
    isAnalysisComplete: false
  },
  mutations: {
    setUser(state, user) {
      state.user = user
      // 保存到本地存储
      localStorage.setItem('user', JSON.stringify(user))
    },
    clearUser(state) {
      state.user = null
      localStorage.removeItem('user')
    },
    setUploadedFile(state, file) {
      state.uploadedFile = file
      if (file?.id) {
        console.log('File ID stored in Vuex:', file.id)
      }
    },
    setAnalysisData(state, data) {
      state.analysisData = data
    },
    setAnalysisComplete(state, status) {
      state.isAnalysisComplete = status
    }
  },
  actions: {
    logout({ commit }) {
      commit('clearUser')
    },
    async uploadFile({ commit }, file) {
      commit('setUploadedFile', file)
    },
    async performAnalysis({ commit }) {
      commit('setAnalysisComplete', true)
    }
  },
  getters: {
    isAuthenticated: state => !!state.user,
    userRole: state => state.user?.role
  }
}) 
