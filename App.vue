<script>
	export default {
		onLaunch: function() {
			console.log('App Launch')

			// #ifdef MP-WEIXIN
			// 初始化微信云开发（用于 wx.cloud.uploadFile 直传图片到对象存储）
			// 环境ID 在微信云托管控制台 → 设置 → 环境ID
			if (wx.cloud) {
				wx.cloud.init({
					env: 'prod-d2gyac5uf38502707', // 替换为你的微信云托管环境ID
					traceUser: true
				})
			}
			// #endif
		},
		onShow: function() {
			console.log('App Show')
		},
		onHide: function() {
			console.log('App Hide')
		}
	}
</script>

<style lang="scss">
	/*每个页面公共css */
	@import '@/uni_modules/uni-scss/index.scss';
	/* #ifndef APP-NVUE */
	@import '@/static/customicons.css';

	page {
		background-color: #F7F4EF;
		color: #1A2744;
		font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Helvetica Neue', 'Microsoft YaHei', sans-serif;
		font-size: 28rpx;
	}

	/* 编辑感衬线：仅用于大标题与大数字 */
	.font-display {
		font-family: 'Songti SC', 'Noto Serif SC', 'STSong', 'SimSun', serif;
	}

	/* 数字等宽感 */
	.font-num {
		font-variant-numeric: tabular-nums;
		font-feature-settings: 'tnum';
		letter-spacing: -0.5rpx;
	}

	/* 卡片通用 */
	.card {
		background-color: #FFFFFF;
		border-radius: 12rpx;
		box-shadow: 0 2rpx 12rpx rgba(27, 39, 64, 0.05);
	}

	/* 缝线虚线分隔 */
	.stitch-line {
		height: 0;
		border-top: 1rpx dashed #CFC9BB;
	}

	/* Staggered list entrance */
	@keyframes rise-in {
		from { opacity: 0; transform: translateY(32rpx); }
		to { opacity: 1; transform: translateY(0); }
	}
	.rise-in {
		animation: rise-in 0.5s cubic-bezier(0.22, 0.9, 0.3, 1) both;
	}

	/* Card entrance with scale */
	@keyframes card-enter {
		from { opacity: 0; transform: scale(0.92) translateY(20rpx); }
		to { opacity: 1; transform: scale(1) translateY(0); }
	}
	.card-enter {
		animation: card-enter 0.45s cubic-bezier(0.34, 1.56, 0.64, 1) both;
	}

	/* Pulse dot for sync indicator */
	@keyframes pulse-glow {
		0%, 100% { opacity: 1; transform: scale(1); }
		50% { opacity: 0.5; transform: scale(1.3); }
	}
	.pulse-dot {
		width: 12rpx;
		height: 12rpx;
		border-radius: 50%;
		background-color: #3E7C59;
		animation: pulse-glow 2s ease-in-out infinite;
	}

	/* 按压反馈 */
	.press {
		transition: transform 0.15s ease, opacity 0.15s ease;
	}
	.press:active {
		transform: scale(0.96);
		opacity: 0.85;
	}
	/* #endif */
</style>
