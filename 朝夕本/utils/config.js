// 环境配置
const ENV = {
  // 开发环境 - 本地后端
  DEVELOPMENT: {
    BASE_URL: 'http://localhost:8080',
    NAME: '开发环境'
  },
  // 生产环境 - 服务器后端
  PRODUCTION: {
    BASE_URL: 'https://zhaoxiben.top',
    NAME: '生产环境'
  }
}

// 当前环境 - 修改这里切换环境
const CURRENT_ENV = 'DEVELOPMENT' // 可选: 'DEVELOPMENT' 或 'PRODUCTION'

// 导出配置
export const BASE_URL = ENV[CURRENT_ENV].BASE_URL
export const ENV_NAME = ENV[CURRENT_ENV].NAME

// 切换环境方法（可在控制台调用）
export const switchEnv = (env) => {
  if (ENV[env]) {
    console.log(`切换到: ${ENV[env].NAME}`)
    console.log(`BASE_URL: ${ENV[env].BASE_URL}`)
    console.log('请修改 utils/config.js 中的 CURRENT_ENV 并重新编译')
    return ENV[env]
  } else {
    console.error('无效的环境:', env)
    console.log('可选环境:', Object.keys(ENV))
  }
}

// 显示当前环境
console.log(`当前环境: ${ENV_NAME}`)
console.log(`API地址: ${BASE_URL}`)
