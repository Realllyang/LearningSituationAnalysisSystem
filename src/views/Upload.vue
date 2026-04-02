<template>
  <div class="upload-container">
    <h2>数据上传</h2>
    
    <div class="upload-box">
      <div class="upload-area" 
           @drop.prevent="handleDrop"
           @dragover.prevent
           @dragenter.prevent>
        
        <input type="file" 
               ref="fileInput"
               @change="handleFileChange"
               accept=".csv,.xlsx,.xls"
               style="display: none">
        
        <div class="upload-content" @click="triggerFileInput">
          <i class="el-icon-upload"></i>
          <div class="upload-text">
            <template v-if="!file">
              <p>点击或拖拽文件到此处上传</p>
              <p class="upload-tip">支持 .csv、.xlsx、.xls 格式</p>
            </template>
            <template v-else>
              <p>已选择文件: {{ file.name }}</p>
            </template>
          </div>
        </div>
      </div>

      <el-button type="primary" 
                 :disabled="!file" 
                 @click="uploadFile"
                 :loading="uploading">
        {{ uploading ? '上传中...' : '开始上传' }}
      </el-button>
    </div>

    <!-- 上传结果提示 -->
    <el-alert
      v-if="uploadStatus.show"
      :title="uploadStatus.message"
      :type="uploadStatus.type"
      show-icon
      @close="uploadStatus.show = false">
    </el-alert>
  </div>
</template>

<script>
import { ref, reactive } from 'vue'
import { useStore } from 'vuex'
import { useRouter } from 'vue-router'
import axios from 'axios'

export default {
  name: 'Upload',
  setup() {
    const store = useStore()
    const router = useRouter()
    const fileInput = ref(null)
    const file = ref(null)
    const uploading = ref(false)
    const uploadStatus = reactive({
      show: false,
      message: '',
      type: 'success'
    })

    // 触发文件选择
    const triggerFileInput = () => {
      fileInput.value.click()
    }

    // 处理文件选择
    const handleFileChange = (event) => {
      const selectedFile = event.target.files[0]
      if (selectedFile) {
        file.value = selectedFile
      }
    }

    // 处理拖拽
    const handleDrop = (event) => {
      const droppedFile = event.dataTransfer.files[0]
      if (droppedFile) {
        file.value = droppedFile
      }
    }

    // 上传文件
    const uploadFile = async () => {
      if (!file.value) return
      
      uploading.value = true
      const formData = new FormData()
      formData.append('file', file.value)

      try {
        const response = await axios.post('http://localhost:8000/api/upload', formData)
        
        // 存储文件ID到Vuex
        store.commit('setUploadedFile', {
          id: response.data.file_id,
          name: file.value.name
        })

        // 将文件ID也保存到 localStorage
        localStorage.setItem('uploadedFileId', response.data.file_id)

        uploadStatus.show = true
        uploadStatus.message = '文件上传成功'
        uploadStatus.type = 'success'

        // 延迟跳转到可视化页面
        setTimeout(() => {
          router.push('/visualization')
        }, 1500)
      } catch (err) {
        uploadStatus.show = true
        uploadStatus.message = err.response?.data?.detail || '上传失败'
        uploadStatus.type = 'error'
      } finally {
        uploading.value = false
      }
    }

    return {
      fileInput,
      file,
      uploading,
      uploadStatus,
      triggerFileInput,
      handleFileChange,
      handleDrop,
      uploadFile
    }
  }
}
</script>

<style scoped>
.upload-container {
  max-width: 800px;
  margin: 20px auto;
  padding: 20px;
}

.upload-box {
  margin: 20px 0;
}

.upload-area {
  border: 2px dashed #dcdfe6;
  border-radius: 6px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  margin-bottom: 20px;
  transition: border-color 0.3s;
}

.upload-area:hover {
  border-color: #409eff;
}

.upload-content {
  padding: 20px;
}

.upload-text {
  margin-top: 10px;
  color: #606266;
}

.upload-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 5px;
}

.el-alert {
  margin-top: 20px;
}
</style> 