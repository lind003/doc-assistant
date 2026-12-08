<template>
  <div>
    <el-upload
      drag
      :http-request="doUpload"
      :show-file-list="false"
      accept=".pdf,.png,.jpg,.jpeg"
    >
      <div style="padding: 30px">
        <p>拖拽文件到这里，或点击上传</p>
        <p style="color: #999; font-size: 13px">支持 PDF / PNG / JPG，扫描件和图片会自动 OCR</p>
      </div>
    </el-upload>
    <el-progress v-if="uploading" :percentage="100" :indeterminate="true" status="warning" />

    <h4>已入库文档（{{ files.length }}）</h4>
    <el-tag v-for="f in files" :key="f" style="margin: 4px">{{ f }}</el-tag>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { uploadFile, getDocuments } from '../api'

const files = ref([])
const uploading = ref(false)

async function refresh() {
  const { data } = await getDocuments()
  files.value = data.files
}

async function doUpload({ file }) {
  uploading.value = true
  try {
    const { data } = await uploadFile(file)
    ElMessage.success(`${data.filename} 入库完成，共 ${data.chunks} 个文档块`)
    refresh()
  } catch (e) {
    ElMessage.error('上传失败：' + (e.response?.data?.detail || '请检查后端'))
  } finally {
    uploading.value = false
  }
}

onMounted(refresh)
</script>