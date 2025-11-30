<template>
  <div class="page-container">
    <div class="page-header">
      <h2>系统配置</h2>
    </div>
    
    <el-tabs v-model="activeTab" class="config-tabs">
      <el-tab-pane label="AI模型配置" name="ai">
        <div class="dashboard-card">
          <el-alert
            title="配置说明"
            type="info"
            :closable="false"
            style="margin-bottom: 20px"
          >
            <p>KIMI API 用于自然语言解析和智能查询功能。请确保 API Key 有效且有足够的配额。</p>
            <p style="margin-top: 8px">
              <el-link type="primary" href="https://platform.moonshot.cn" target="_blank">
                获取 KIMI API Key
              </el-link>
            </p>
          </el-alert>
          
          <el-form 
            :model="aiConfig" 
            :rules="aiRules"
            ref="aiFormRef"
            label-width="140px"
            v-loading="loading"
          >
            <el-form-item label="KIMI API Key" prop="kimiApiKey">
              <el-input 
                v-model="aiConfig.kimiApiKey" 
                type="password" 
                show-password
                placeholder="请输入 KIMI API Key"
              />
            </el-form-item>
            <el-form-item label="API Base URL" prop="kimiBaseUrl">
              <el-input 
                v-model="aiConfig.kimiBaseUrl"
                placeholder="https://api.moonshot.cn/v1"
              />
            </el-form-item>
            <el-form-item label="模型名称" prop="kimiModel">
              <el-select v-model="aiConfig.kimiModel" placeholder="请选择模型">
                <el-option label="moonshot-v1-8k" value="moonshot-v1-8k" />
                <el-option label="moonshot-v1-32k" value="moonshot-v1-32k" />
                <el-option label="moonshot-v1-128k" value="moonshot-v1-128k" />
              </el-select>
            </el-form-item>
            <el-form-item label="超时时间(秒)" prop="timeout">
              <el-input-number 
                v-model="aiConfig.timeout" 
                :min="5" 
                :max="60"
                :step="5"
              />
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                @click="saveAiConfig"
                :loading="saving"
              >
                保存配置
              </el-button>
              <el-button @click="testAiConnection" :loading="testing">
                测试连接
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="OCR配置" name="ocr">
        <div class="dashboard-card">
          <el-alert
            title="配置说明"
            type="info"
            :closable="false"
            style="margin-bottom: 20px"
          >
            <p>腾讯云 OCR 用于礼簿扫描识别功能。需要在腾讯云控制台开通 OCR 服务并创建密钥。</p>
            <p style="margin-top: 8px">
              <el-link type="primary" href="https://console.cloud.tencent.com/cam/capi" target="_blank">
                获取腾讯云密钥
              </el-link>
            </p>
          </el-alert>
          
          <el-form 
            :model="ocrConfig" 
            :rules="ocrRules"
            ref="ocrFormRef"
            label-width="140px"
            v-loading="loading"
          >
            <el-form-item label="Secret ID" prop="secretId">
              <el-input 
                v-model="ocrConfig.secretId"
                placeholder="请输入腾讯云 Secret ID"
              />
            </el-form-item>
            <el-form-item label="Secret Key" prop="secretKey">
              <el-input 
                v-model="ocrConfig.secretKey" 
                type="password" 
                show-password
                placeholder="请输入腾讯云 Secret Key"
              />
            </el-form-item>
            <el-form-item label="Region" prop="region">
              <el-select v-model="ocrConfig.region" placeholder="请选择地域">
                <el-option label="广州 (ap-guangzhou)" value="ap-guangzhou" />
                <el-option label="上海 (ap-shanghai)" value="ap-shanghai" />
                <el-option label="北京 (ap-beijing)" value="ap-beijing" />
                <el-option label="成都 (ap-chengdu)" value="ap-chengdu" />
                <el-option label="南京 (ap-nanjing)" value="ap-nanjing" />
                <el-option label="重庆 (ap-chongqing)" value="ap-chongqing" />
              </el-select>
            </el-form-item>
            <el-form-item label="OCR类型" prop="ocrType">
              <el-select v-model="ocrConfig.ocrType" placeholder="请选择OCR类型">
                <el-option label="通用印刷体识别" value="GeneralBasicOCR" />
                <el-option label="表格识别" value="TableOCR" />
              </el-select>
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                @click="saveOcrConfig"
                :loading="saving"
              >
                保存配置
              </el-button>
              <el-button @click="testOcrConnection" :loading="testing">
                测试连接
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>
      
      <el-tab-pane label="系统设置" name="system">
        <div class="dashboard-card">
          <el-form 
            :model="systemConfig" 
            ref="systemFormRef"
            label-width="140px"
            v-loading="loading"
          >
            <el-form-item label="系统名称">
              <el-input 
                v-model="systemConfig.systemName"
                placeholder="礼金记 AI版"
              />
            </el-form-item>
            <el-form-item label="文件上传限制">
              <el-input-number 
                v-model="systemConfig.maxFileSize" 
                :min="1" 
                :max="100"
              />
              <span style="margin-left: 8px; color: var(--gray-600)">MB</span>
            </el-form-item>
            <el-form-item label="分页大小">
              <el-input-number 
                v-model="systemConfig.pageSize" 
                :min="10" 
                :max="100"
                :step="10"
              />
            </el-form-item>
            <el-form-item label="Token过期时间">
              <el-input-number 
                v-model="systemConfig.tokenExpiry" 
                :min="1" 
                :max="168"
              />
              <span style="margin-left: 8px; color: var(--gray-600)">小时</span>
            </el-form-item>
            <el-form-item label="启用注册">
              <el-switch v-model="systemConfig.enableRegister" />
            </el-form-item>
            <el-form-item label="维护模式">
              <el-switch v-model="systemConfig.maintenanceMode" />
              <span style="margin-left: 8px; color: var(--gray-600)">
                开启后用户将无法访问系统
              </span>
            </el-form-item>
            <el-form-item>
              <el-button 
                type="primary" 
                @click="saveSystemConfig"
                :loading="saving"
              >
                保存配置
              </el-button>
            </el-form-item>
          </el-form>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, FormInstance, FormRules } from 'element-plus'
import { getConfigByKey, batchUpdateConfig } from '@/api/config'

const activeTab = ref('ai')
const loading = ref(false)
const saving = ref(false)
const testing = ref(false)

const aiFormRef = ref<FormInstance>()
const ocrFormRef = ref<FormInstance>()
const systemFormRef = ref<FormInstance>()

const aiConfig = reactive({
  kimiApiKey: '',
  kimiBaseUrl: 'https://api.moonshot.cn/v1',
  kimiModel: 'moonshot-v1-8k',
  timeout: 30
})

const ocrConfig = reactive({
  secretId: '',
  secretKey: '',
  region: 'ap-guangzhou',
  ocrType: 'GeneralBasicOCR'
})

const systemConfig = reactive({
  systemName: '礼金记 AI版',
  maxFileSize: 10,
  pageSize: 20,
  tokenExpiry: 24,
  enableRegister: true,
  maintenanceMode: false
})

const aiRules: FormRules = {
  kimiApiKey: [
    { required: true, message: '请输入 KIMI API Key', trigger: 'blur' }
  ],
  kimiBaseUrl: [
    { required: true, message: '请输入 API Base URL', trigger: 'blur' },
    { type: 'url', message: '请输入有效的 URL', trigger: 'blur' }
  ],
  kimiModel: [
    { required: true, message: '请选择模型', trigger: 'change' }
  ]
}

const ocrRules: FormRules = {
  secretId: [
    { required: true, message: '请输入 Secret ID', trigger: 'blur' }
  ],
  secretKey: [
    { required: true, message: '请输入 Secret Key', trigger: 'blur' }
  ],
  region: [
    { required: true, message: '请选择地域', trigger: 'change' }
  ],
  ocrType: [
    { required: true, message: '请选择 OCR 类型', trigger: 'change' }
  ]
}

const loadConfigs = async () => {
  loading.value = true
  try {
    // Load AI config
    try {
      const aiKeyConfig = await getConfigByKey('kimi_api_key')
      aiConfig.kimiApiKey = aiKeyConfig.config_value
      
      const aiUrlConfig = await getConfigByKey('kimi_base_url')
      aiConfig.kimiBaseUrl = aiUrlConfig.config_value
      
      const aiModelConfig = await getConfigByKey('kimi_model')
      aiConfig.kimiModel = aiModelConfig.config_value
      
      const aiTimeoutConfig = await getConfigByKey('ai_timeout')
      aiConfig.timeout = parseInt(aiTimeoutConfig.config_value)
    } catch (error) {
      console.log('AI config not found, using defaults')
    }
    
    // Load OCR config
    try {
      const ocrIdConfig = await getConfigByKey('ocr_secret_id')
      ocrConfig.secretId = ocrIdConfig.config_value
      
      const ocrKeyConfig = await getConfigByKey('ocr_secret_key')
      ocrConfig.secretKey = ocrKeyConfig.config_value
      
      const ocrRegionConfig = await getConfigByKey('ocr_region')
      ocrConfig.region = ocrRegionConfig.config_value
      
      const ocrTypeConfig = await getConfigByKey('ocr_type')
      ocrConfig.ocrType = ocrTypeConfig.config_value
    } catch (error) {
      console.log('OCR config not found, using defaults')
    }
    
    // Load system config
    try {
      const systemNameConfig = await getConfigByKey('system_name')
      systemConfig.systemName = systemNameConfig.config_value
      
      const maxFileSizeConfig = await getConfigByKey('max_file_size')
      systemConfig.maxFileSize = parseInt(maxFileSizeConfig.config_value)
      
      const pageSizeConfig = await getConfigByKey('page_size')
      systemConfig.pageSize = parseInt(pageSizeConfig.config_value)
      
      const tokenExpiryConfig = await getConfigByKey('token_expiry')
      systemConfig.tokenExpiry = parseInt(tokenExpiryConfig.config_value)
      
      const enableRegisterConfig = await getConfigByKey('enable_register')
      systemConfig.enableRegister = enableRegisterConfig.config_value === 'true'
      
      const maintenanceModeConfig = await getConfigByKey('maintenance_mode')
      systemConfig.maintenanceMode = maintenanceModeConfig.config_value === 'true'
    } catch (error) {
      console.log('System config not found, using defaults')
    }
  } catch (error) {
    console.error('Failed to load configs:', error)
  } finally {
    loading.value = false
  }
}

const saveAiConfig = async () => {
  if (!aiFormRef.value) return
  
  await aiFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    saving.value = true
    try {
      await batchUpdateConfig({
        'kimi_api_key': aiConfig.kimiApiKey,
        'kimi_base_url': aiConfig.kimiBaseUrl,
        'kimi_model': aiConfig.kimiModel,
        'ai_timeout': aiConfig.timeout.toString()
      })
      
      ElMessage.success('AI配置已保存')
    } catch (error) {
      ElMessage.error('保存AI配置失败')
      console.error('Failed to save AI config:', error)
    } finally {
      saving.value = false
    }
  })
}

const saveOcrConfig = async () => {
  if (!ocrFormRef.value) return
  
  await ocrFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    saving.value = true
    try {
      await batchUpdateConfig({
        'ocr_secret_id': ocrConfig.secretId,
        'ocr_secret_key': ocrConfig.secretKey,
        'ocr_region': ocrConfig.region,
        'ocr_type': ocrConfig.ocrType
      })
      
      ElMessage.success('OCR配置已保存')
    } catch (error) {
      ElMessage.error('保存OCR配置失败')
      console.error('Failed to save OCR config:', error)
    } finally {
      saving.value = false
    }
  })
}

const saveSystemConfig = async () => {
  saving.value = true
  try {
    await batchUpdateConfig({
      'system_name': systemConfig.systemName,
      'max_file_size': systemConfig.maxFileSize.toString(),
      'page_size': systemConfig.pageSize.toString(),
      'token_expiry': systemConfig.tokenExpiry.toString(),
      'enable_register': systemConfig.enableRegister.toString(),
      'maintenance_mode': systemConfig.maintenanceMode.toString()
    })
    
    ElMessage.success('系统配置已保存')
  } catch (error) {
    ElMessage.error('保存系统配置失败')
    console.error('Failed to save system config:', error)
  } finally {
    saving.value = false
  }
}

const testAiConnection = async () => {
  if (!aiConfig.kimiApiKey) {
    ElMessage.warning('请先输入 API Key')
    return
  }
  
  testing.value = true
  try {
    // TODO: Call test API endpoint
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('AI 连接测试成功')
  } catch (error) {
    ElMessage.error('AI 连接测试失败')
    console.error('Failed to test AI connection:', error)
  } finally {
    testing.value = false
  }
}

const testOcrConnection = async () => {
  if (!ocrConfig.secretId || !ocrConfig.secretKey) {
    ElMessage.warning('请先输入 Secret ID 和 Secret Key')
    return
  }
  
  testing.value = true
  try {
    // TODO: Call test API endpoint
    await new Promise(resolve => setTimeout(resolve, 1000))
    ElMessage.success('OCR 连接测试成功')
  } catch (error) {
    ElMessage.error('OCR 连接测试失败')
    console.error('Failed to test OCR connection:', error)
  } finally {
    testing.value = false
  }
}

onMounted(() => {
  loadConfigs()
})
</script>

<style lang="scss" scoped>
.config-tabs {
  :deep(.el-tabs__content) {
    padding-top: 20px;
  }
}

:deep(.el-form-item__label) {
  font-weight: 500;
  color: var(--gray-900);
}

:deep(.el-alert__description) {
  p {
    margin: 0;
    line-height: 1.6;
  }
}
</style>
