<template>
  <div class="page-container">
    <div class="page-header">
      <h2>数据看板</h2>
    </div>
    
    <!-- Stats Cards -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon">
            <el-icon :size="32" color="#D8322C"><User /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-title">日活用户 (DAU)</div>
            <div class="stat-value">{{ stats.dau.toLocaleString() }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon">
            <el-icon :size="32" color="#1ABC73"><UserFilled /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-title">月活用户 (MAU)</div>
            <div class="stat-value">{{ stats.mau.toLocaleString() }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon">
            <el-icon :size="32" color="#F39C12"><Plus /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-title">今日新增</div>
            <div class="stat-value">{{ stats.new_users_today.toLocaleString() }}</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card">
          <div class="stat-icon">
            <el-icon :size="32" color="#16A085"><TrendCharts /></el-icon>
          </div>
          <div class="stat-content">
            <div class="stat-title">留存率</div>
            <div class="stat-value">{{ stats.retention_rate.toFixed(1) }}%</div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- Charts -->
    <el-row :gutter="20">
      <el-col :span="12">
        <div class="dashboard-card">
          <h3>用户增长趋势</h3>
          <v-chart 
            v-if="userTrendData.length > 0"
            :option="userTrendOption" 
            :loading="loading"
            style="height: 350px"
          />
          <div v-else class="chart-placeholder">
            <el-empty description="暂无数据" />
          </div>
        </div>
      </el-col>
      <el-col :span="12">
        <div class="dashboard-card">
          <h3>功能使用统计</h3>
          <v-chart 
            v-if="featureUsageData.length > 0"
            :option="featureUsageOption" 
            :loading="loading"
            style="height: 350px"
          />
          <div v-else class="chart-placeholder">
            <el-empty description="暂无数据" />
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted } from 'vue'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import VChart from 'vue-echarts'
import { User, UserFilled, Plus, TrendCharts } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { getDashboardStats, getUserTrend, getFeatureUsage } from '@/api/stats'
import type { DashboardStats, UserTrend, FeatureUsage } from '@/api/stats'

// Register ECharts components
use([
  CanvasRenderer,
  LineChart,
  BarChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const loading = ref(false)
const stats = ref<DashboardStats>({
  dau: 0,
  mau: 0,
  new_users_today: 0,
  new_users_month: 0,
  retention_rate: 0,
  total_users: 0,
  active_users: 0,
  total_records: 0
})

const userTrendData = ref<UserTrend[]>([])
const featureUsageData = ref<FeatureUsage[]>([])

// User trend chart option
const userTrendOption = computed(() => ({
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'cross'
    }
  },
  legend: {
    data: ['新增用户', '活跃用户'],
    bottom: 0
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '12%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    boundaryGap: false,
    data: userTrendData.value.map(item => item.date)
  },
  yAxis: {
    type: 'value'
  },
  series: [
    {
      name: '新增用户',
      type: 'line',
      smooth: true,
      data: userTrendData.value.map(item => item.new_users),
      itemStyle: {
        color: '#D8322C'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(216, 50, 44, 0.3)' },
            { offset: 1, color: 'rgba(216, 50, 44, 0.05)' }
          ]
        }
      }
    },
    {
      name: '活跃用户',
      type: 'line',
      smooth: true,
      data: userTrendData.value.map(item => item.active_users),
      itemStyle: {
        color: '#1ABC73'
      },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(26, 188, 115, 0.3)' },
            { offset: 1, color: 'rgba(26, 188, 115, 0.05)' }
          ]
        }
      }
    }
  ]
}))

// Feature usage chart option
const featureUsageOption = computed(() => ({
  tooltip: {
    trigger: 'axis',
    axisPointer: {
      type: 'shadow'
    }
  },
  legend: {
    data: ['使用次数', '使用人数'],
    bottom: 0
  },
  grid: {
    left: '3%',
    right: '4%',
    bottom: '12%',
    containLabel: true
  },
  xAxis: {
    type: 'category',
    data: featureUsageData.value.map(item => item.feature)
  },
  yAxis: [
    {
      type: 'value',
      name: '使用次数',
      position: 'left'
    },
    {
      type: 'value',
      name: '使用人数',
      position: 'right'
    }
  ],
  series: [
    {
      name: '使用次数',
      type: 'bar',
      data: featureUsageData.value.map(item => item.usage_count),
      itemStyle: {
        color: '#D8322C'
      }
    },
    {
      name: '使用人数',
      type: 'bar',
      yAxisIndex: 1,
      data: featureUsageData.value.map(item => item.user_count),
      itemStyle: {
        color: '#F5A623'
      }
    }
  ]
}))

const fetchStats = async () => {
  loading.value = true
  try {
    stats.value = await getDashboardStats()
  } catch (error) {
    ElMessage.error('获取统计数据失败')
    console.error('Failed to fetch dashboard stats:', error)
  } finally {
    loading.value = false
  }
}

const fetchUserTrend = async () => {
  try {
    userTrendData.value = await getUserTrend(30)
  } catch (error) {
    console.error('Failed to fetch user trend:', error)
  }
}

const fetchFeatureUsage = async () => {
  try {
    featureUsageData.value = await getFeatureUsage()
  } catch (error) {
    console.error('Failed to fetch feature usage:', error)
  }
}

onMounted(() => {
  fetchStats()
  fetchUserTrend()
  fetchFeatureUsage()
})
</script>

<style lang="scss" scoped>
.stats-row {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  
  .stat-icon {
    flex-shrink: 0;
    width: 64px;
    height: 64px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--gray-050);
    border-radius: 12px;
  }
  
  .stat-content {
    flex: 1;
    min-width: 0;
  }
}

.dashboard-card {
  h3 {
    font-size: 16px;
    font-weight: 500;
    color: var(--gray-900);
    margin-bottom: 16px;
  }
}

.chart-placeholder {
  height: 350px;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>
