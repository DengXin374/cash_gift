<template>
  <div class="page-container">
    <div class="page-header">
      <h2>用户管理</h2>
    </div>
    
    <!-- Search Form -->
    <div class="search-form">
      <el-form :inline="true" :model="searchForm">
        <el-form-item label="昵称">
          <el-input 
            v-model="searchForm.keyword" 
            placeholder="请输入昵称或OpenID" 
            clearable 
            style="width: 200px"
            @keyup.enter="handleSearch"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="全部" clearable style="width: 120px">
            <el-option label="正常" :value="1" />
            <el-option label="禁用" :value="0" />
          </el-select>
        </el-form-item>
        <el-form-item label="注册日期">
          <el-date-picker
            v-model="dateRange"
            type="daterange"
            range-separator="至"
            start-placeholder="开始日期"
            end-placeholder="结束日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
            style="width: 240px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSearch" :icon="Search">搜索</el-button>
          <el-button @click="handleReset" :icon="Refresh">重置</el-button>
        </el-form-item>
      </el-form>
    </div>
    
    <!-- User Table -->
    <div class="dashboard-card">
      <el-table 
        :data="users" 
        v-loading="loading" 
        stripe
        :row-style="{ height: '48px' }"
        :header-row-style="{ height: '48px' }"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column label="用户" min-width="200">
          <template #default="{ row }">
            <div class="user-cell">
              <el-avatar :size="32" :src="row.avatar_url">
                {{ row.nickname?.charAt(0) || '?' }}
              </el-avatar>
              <span class="nickname">{{ row.nickname || '未设置' }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="openid" label="OpenID" min-width="200" show-overflow-tooltip />
        <el-table-column prop="mobile" label="手机号" width="130">
          <template #default="{ row }">
            {{ row.mobile || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="180" />
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button
              v-if="row.status === 1"
              type="danger"
              link
              size="small"
              @click="handleDisable(row)"
            >
              禁用
            </el-button>
            <el-button
              v-else
              type="success"
              link
              size="small"
              @click="handleEnable(row)"
            >
              启用
            </el-button>
            <el-button
              type="primary"
              link
              size="small"
              @click="handleViewDetail(row)"
            >
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.page_size"
        :total="pagination.total"
        :page-sizes="[10, 20, 50, 100]"
        layout="total, sizes, prev, pager, next, jumper"
        class="pagination"
        @size-change="fetchUsers"
        @current-change="fetchUsers"
      />
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Search, Refresh } from '@element-plus/icons-vue'
import { getUserList, updateUserStatus } from '@/api/users'
import type { User, UserListParams } from '@/types'

const loading = ref(false)
const users = ref<User[]>([])

const searchForm = reactive({
  keyword: '',
  status: undefined as number | undefined
})

const dateRange = ref<[string, string] | null>(null)

const pagination = reactive({
  page: 1,
  page_size: 20,
  total: 0
})

const fetchUsers = async () => {
  loading.value = true
  try {
    const params: UserListParams = {
      page: pagination.page,
      page_size: pagination.page_size
    }
    
    if (searchForm.keyword) {
      params.keyword = searchForm.keyword
    }
    
    if (searchForm.status !== undefined) {
      params.status = searchForm.status
    }
    
    if (dateRange.value) {
      params.start_date = dateRange.value[0]
      params.end_date = dateRange.value[1]
    }
    
    const response = await getUserList(params)
    users.value = response.items
    pagination.total = response.total
  } catch (error) {
    ElMessage.error('获取用户列表失败')
    console.error('Failed to fetch users:', error)
  } finally {
    loading.value = false
  }
}

const handleSearch = () => {
  pagination.page = 1
  fetchUsers()
}

const handleReset = () => {
  searchForm.keyword = ''
  searchForm.status = undefined
  dateRange.value = null
  handleSearch()
}

const handleDisable = async (user: User) => {
  try {
    await ElMessageBox.confirm(
      `确定要禁用用户 "${user.nickname}" 吗？禁用后该用户将无法登录系统。`, 
      '禁用用户', 
      {
        confirmButtonText: '确定禁用',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    )
    
    await updateUserStatus(user.id, 0)
    ElMessage.success('用户已禁用')
    fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('禁用用户失败')
      console.error('Failed to disable user:', error)
    }
  }
}

const handleEnable = async (user: User) => {
  try {
    await ElMessageBox.confirm(
      `确定要启用用户 "${user.nickname}" 吗？`, 
      '启用用户', 
      {
        confirmButtonText: '确定启用',
        cancelButtonText: '取消',
        type: 'info'
      }
    )
    
    await updateUserStatus(user.id, 1)
    ElMessage.success('用户已启用')
    fetchUsers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('启用用户失败')
      console.error('Failed to enable user:', error)
    }
  }
}

const handleViewDetail = (user: User) => {
  ElMessage.info(`查看用户详情: ${user.nickname} (ID: ${user.id})`)
  // TODO: Navigate to user detail page or show detail dialog
}

onMounted(() => {
  fetchUsers()
})
</script>

<style lang="scss" scoped>
.search-form {
  :deep(.el-form-item) {
    margin-bottom: 16px;
  }
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 12px;
  
  .nickname {
    font-weight: 500;
    color: var(--gray-900);
  }
}

.pagination {
  margin-top: 20px;
  justify-content: flex-end;
}

// Table row hover effect
:deep(.el-table__row) {
  transition: background-color 0.2s;
  
  &:hover {
    background-color: var(--gray-050) !important;
  }
}
</style>
