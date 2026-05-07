<script>
	export default {
		onLaunch: function() {
			console.log('App Launch')
			// 检查登录状态
			this.checkLoginStatus()
		},
		onShow: function() {
			console.log('App Show')
		},
		onHide: function() {
			console.log('App Hide')
		},
		methods: {
			// 检查登录状态
			checkLoginStatus() {
				const token = uni.getStorageSync('uni_id_token')
				const pages = getCurrentPages()
				const currentPage = pages[pages.length - 1]
				const currentRoute = currentPage ? currentPage.route : ''
				
				// 如果不在登录页面且没有token，跳转到登录页
				if (!token && !currentRoute.includes('login')) {
					uni.reLaunch({
						url: '/pages/login/login'
					})
				}
			}
		}
	}
</script>

<style>
	/* 全局样式 */
	page {
		font-family: 'Be Vietnam Pro', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
		background-color: #f9f9fb;
	}
	
	/* Material Icons */
	.material-icons {
		font-family: 'Material Symbols Outlined';
		font-weight: normal;
		font-style: normal;
		font-size: 24px;
		line-height: 1;
		letter-spacing: normal;
		text-transform: none;
		display: inline-block;
		white-space: nowrap;
		word-wrap: normal;
		direction: ltr;
		-webkit-font-feature-settings: 'liga';
		-webkit-font-smoothing: antialiased;
	}
	
	/* 新拟态卡片 */
	.neumorphic-card {
		background: #ffffff;
		box-shadow: 4px 4px 8px rgba(0,0,0,0.04), -4px -4px 8px rgba(255,255,255,1);
	}
	
	.neumorphic-flat {
		box-shadow: 6px 6px 12px rgba(0,0,0,0.04), -6px -6px 12px rgba(255,255,255,1);
	}
	
	.neumorphic-inset {
		background: #f3f3f6;
		box-shadow: inset 4px 4px 8px rgba(0,0,0,0.05), inset -4px -4px 8px rgba(255,255,255,0.9);
	}
	
	/* 渐变背景 */
	.time-gradient-bg {
		background: radial-gradient(circle at 0% 0%, #ffad94 0%, transparent 40%),
					radial-gradient(circle at 100% 100%, #d6e3ff 0%, transparent 40%),
					#f9f9fb;
	}
	
	/* 字体 */
	.font-headline {
		font-family: 'Manrope', -apple-system, sans-serif;
	}
	
	.font-body {
		font-family: 'Be Vietnam Pro', -apple-system, sans-serif;
	}
	
	.font-label {
		font-family: 'Manrope', -apple-system, sans-serif;
	}
	
	/* 隐藏滚动条 */
	.no-scrollbar::-webkit-scrollbar {
		display: none;
	}
	.no-scrollbar {
		-ms-overflow-style: none;
		scrollbar-width: none;
	}
</style>
