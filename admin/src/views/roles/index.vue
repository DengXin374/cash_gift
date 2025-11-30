<template>
  <div class="page-container">
    <div class="page-header">
      <h2>权限管理</h2>
      <el-button type="primary" @click="handleAdd" :icon="Plus">新增角色</el-button>
    </div>
    
    <div class="dashboard-card">
      <el-table 
        :data="roles" 
        v-loading="loading" 
        stripe
        :row-style="{ height: '48px' }"
        :header-row-style="{ height: '48px' }"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="角色名称" width="150">
          <template #default="{ row }">
            <span style="font-weight: 500; color: var(--gray-900)">{{ row.name }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" min-width="200" />
        <el-table-column label="权限" min-width="300">
          <template #default="{ row }">
            <div class="permissions-cell">
              <el-tag
                v-for="perm in row.permissions.slice(0, 5)"
                :key="perm"
                size="small"
                class="permission-tag"
                type="info"
              >
                {{ formatPermission(perm) }}
              </el-tag>
              <el-tag v-if="row.permissions.length > 5" size="small" type="info">
                +{{ row.permissions.length - 5 }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="150" fixed="right" align="center">
          <template #default="{ row }">
            <el-button 
              type="primary" 
              link 
              size="small"
              @click="handleEdit(row)"
              :disabled="row.id === 1"
            >
              编辑
            </el-button>
            <el-button 
              type="danger" 
              link 
              size="small"
              @click="handleDelete(row)"
              :disabled="row.id === 1"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- Role Dialog -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="roleForm" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="角色名称" prop="name">
          <el-input v-model="roleForm.name" placeholder="请输入角色名称" />
        </el-form-item>
        <el-form-item label="角色描述" prop="description">
          <el-input 
            v-model="roleForm.description" 
            type="textarea" 
            :rows="3"
            placeholder="请输入角色描述"
          />
        </el-form-item>
        <el-form-item label="权限分配" prop="permissions">
          <el-tree
            ref="treeRef"
            :data="permissionTree"
            show-checkbox
            node-key="value"
            :default-checked-keys="roleForm.permissions"
            :props="{ children: 'children', label: 'label' }"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          确定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox, FormInstance, FormRules } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getRoleList, createRole, updateRole, deleteRole } from '@/api/roles'
import type { Role } from '@/types'

const loading = ref(false)
const roles = ref<Role[]>([])
const dialogVisible = ref(false)
const submitting = ref(false)
const formRef = ref<FormInstance>()
const treeRef = ref()

const editingRole = ref<Role | null>(null)

const dialogTitle = computed(() => {
  return editingRole.value ? '编辑角色' : '新增角色'
})

const roleForm = reactive({
  name: '',
  description: '',
  permissions: [] as string[]
})

const rules: FormRules = {
  name: [
    { required: true, message: '请输入角色名称', trigger: 'blur' },
    { min: 2, max: 32, message: '长度在 2 到 32 个字符', trigger: 'blur' }
  ],
  description: [
    { max: 255, message: '长度不能超过 255 个字符', trigger: 'blur' }
  ]
}

// Permission tree structure
const permissionTree = [
  {
    label: '数据看板',
    value: 'dashboard:view',
    children: [
      { label: '查看统计数据', value: 'dashboard:view' },
      { label: '导出报表', value: 'dashboard:export' }
    ]
  },
  {
    label: '用户管理',
    value: 'user:view',
    children: [
      { label: '查看用户', value: 'user:view' },
      { label: '管理用户', value: 'user:manage' },
      { label: '禁用用户', value: 'user:disable' }
    ]
  },
  {
    label: '权限管理',
    value: 'role:view',
    children: [
      { label: '查看角色', value: 'role:view' },
      { label: '创建角色', value: 'role:create' },
      { label: '编辑角色', value: 'role:edit' },
      { label: '删除角色', value: 'role:delete' }
    ]
  },
  {
    label: '系统配置',
    value: 'config:view',
    children: [
      { label: '查看配置', value: 'config:view' },
      { label: '修改配置', value: 'config:edit' }
    ]
  }
]

const formatPermission = (perm: string) => {
  if (perm === '*') return '所有权限'
  const map: Record<string, string> = {
    'dashboard:view': '查看看板',
    'dashboard:export': '导出报表',
    'user:view': '查看用户',
    'user:manage': '管理用户',
    'user:disable': '禁用用户',
    'role:view': '查看角色',
    'role:create': '创建角色',
    'role:edit': '编辑角色',
    'role:delete': '删除角色',
    'config:view': '查看配置',
    'config:edit': '修改配置'
  }
  return map[perm] || perm
}

const fetchRoles = async () => {
  loading.value = true
  try {
    const response = await getRoleList()
    roles.value = response.items
  } catch (error) {
    ElMessage.error('获取角色列表失败')
    console.error('Failed to fetch roles:', error)
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  editingRole.value = null
  roleForm.name = ''
  roleForm.description = ''
  roleForm.permissions = []
  dialogVisible.value = true
  
  // Reset tree selection
  setTimeout(() => {
    treeRef.value?.setCheckedKeys([])
  }, 100)
}

const handleEdit = (role: Role) => {
  editingRole.value = role
  roleForm.name = role.name
  roleForm.description = role.description
  roleForm.permissions = [...role.permissions]
  dialogVisible.value = true
  
  // Set tree selection
  setTimeout(() => {
    treeRef.value?.setCheckedKeys(role.permissions)
  }, 100)
}

const handleSubmit = async () => {
  if (!formRef.value) return
  
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      // Get selected permissions from tree
      const checkedKeys = treeRef.value.getCheckedKeys()
      const halfCheckedKeys = treeRef.value.getHalfCheckedKeys()
      const allPermissions = [...checkedKeys, ...halfCheckedKeys]
      
      const data = {
        name: roleForm.name,
        description: roleForm.description,
        permissions: allPermissions
      }
      
      if (editingRole.value) {
        await updateRole(editingRole.value.id, data)
        ElMessage.success('角色更新成功')
      } else {
        await createRole(data)
        ElMessage.success('角色创建成功')
      }
      
      dialogVisible.value = false
      fetchRoles()
    } catch (error) {
      ElMessage.error(editingRole.value ? '更新角色失败' : '创建角色失败')
      console.error('Failed to save role:', error)
    } finally {
      submitting.value = false
    }
  })
}

const handleDelete = async (role: Role) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除角色 "${role.name}" 吗？删除后无法恢复。`, 
      '删除角色', 
      {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    )
    
    await deleteRole(role.id)
    ElMessage.success('角色已删除')
    fetchRoles()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除角色失败')
      console.error('Failed to delete role:', error)
    }
  }
}

onMounted(() => {
  fetchRoles()
})
</script>

<style lang="scss" scoped>
.permissions-cell {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.permission-tag {
  margin: 0;
}

// Table row hover effect
:deep(.el-table__row) {
  transition: background-color 0.2s;
  
  &:hover {
    background-color: var(--gray-050) !important;
  }
}
</style>
