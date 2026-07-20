<template>
	<view class="page" :style="{ paddingTop: statusBarHeight + 'px' }">
		<!-- 顶部：店名 + 当前视图标题 -->
		<view class="header">
			<view class="brand">
				<view class="brand-row">
					<text class="brand-mark font-display">蓝染衣橱</text>
					<view class="status-dot" :class="{ online: isOnline, offline: !isOnline }"></view>
				</view>
				<text class="brand-sub">ATELIER INVENTORY</text>
			</view>
			<text class="view-title font-display">{{ viewTitle }}</text>
		</view>

		<!-- 三视图 -->
		<view class="views">
			<inventory-view v-show="current === 'inventory'" ref="inventoryView"></inventory-view>
			<ledger-view v-show="current === 'ledger'" ref="ledgerView"></ledger-view>
			<stats-view v-show="current === 'stats'" ref="statsView"></stats-view>
		</view>

		<!-- 底部导航 -->
		<custom-tabbar :current="current" @change="onTabChange" @quick="openQuick"></custom-tabbar>

		<!-- 快捷操作弹层 -->
		<uni-popup ref="quickPopup" type="bottom" :safe-area="true">
			<view class="quick-panel">
				<view class="quick-handle"></view>
				<text class="quick-title font-display">开始一笔</text>
				<view class="quick-actions">
					<view class="quick-btn press" @click="goStockAdd">
						<view class="quick-icon" style="background-color: rgba(46, 74, 122, 0.1);">
							<uni-icons type="download" size="26" color="#2E4A7A"></uni-icons>
						</view>
						<text class="quick-name">商品入库</text>
						<text class="quick-desc">录入新款或补货</text>
					</view>
					<view class="quick-btn press" @click="goRecordAdd">
						<view class="quick-icon" style="background-color: rgba(62, 124, 89, 0.12);">
							<uni-icons type="compose" size="26" color="#3E7C59"></uni-icons>
						</view>
						<text class="quick-name">记一笔</text>
						<text class="quick-desc">收入或支出</text>
					</view>
				</view>
			</view>
		</uni-popup>
	</view>
</template>

<script>
	import { loadStore } from '@/common/store.js'
	import { checkHealth } from '@/common/api.js'

	export default {
		data() {
			return {
				current: 'inventory',
				statusBarHeight: 20,
				isOnline: true
			}
		},
		computed: {
			viewTitle() {
				return { inventory: '库存', ledger: '记账', stats: '概览' }[this.current]
			}
		},
		onLoad() {
			loadStore()
			checkHealth().then(() => {
				this.isOnline = true
				console.log('后端连接正常')
			}).catch(() => {
				this.isOnline = false
				uni.showToast({ title: '离线模式', icon: 'none' })
			})
			const win = uni.getWindowInfo ? uni.getWindowInfo() : uni.getSystemInfoSync()
			this.statusBarHeight = win.statusBarHeight || 20
		},
		onShow() {
			loadStore()
			this.refreshCurrent()
		},
		methods: {
			onTabChange(key) {
				this.current = key
				this.refreshCurrent()
			},
			refreshCurrent() {
				loadStore()
				const refMap = { inventory: 'inventoryView', ledger: 'ledgerView', stats: 'statsView' }
				const ref = this.$refs[refMap[this.current]]
				if (ref && ref.reload) ref.reload()
			},
			openQuick() {
				this.$refs.quickPopup.open()
			},
			closeQuick() {
				this.$refs.quickPopup.close()
			},
			goStockAdd() {
				this.closeQuick()
				uni.navigateTo({ url: '/pages/stock-add/stock-add' })
			},
			goRecordAdd() {
				this.closeQuick()
				uni.navigateTo({ url: '/pages/record-add/record-add' })
			}
		}
	}
</script>

<style lang="scss" scoped>
	.page {
		display: flex;
		flex-direction: column;
		height: 100vh;
		box-sizing: border-box;
	}

	.header {
		display: flex;
		align-items: flex-end;
		justify-content: space-between;
		padding: 16rpx 32rpx 20rpx;
	}

	.brand {
		display: flex;
		flex-direction: column;
	}

	.brand-row {
		display: flex;
		align-items: center;
		gap: 8rpx;
	}

	.status-dot {
		width: 14rpx;
		height: 14rpx;
		border-radius: 50%;
	}

	.status-dot.online {
		background-color: #3E7C59;
	}

	.status-dot.offline {
		background-color: #9A9484;
	}

	.brand-mark {
		font-size: 40rpx;
		font-weight: 700;
		color: #1B2740;
		letter-spacing: 4rpx;
	}

	.brand-sub {
		font-size: 16rpx;
		color: #9A9484;
		letter-spacing: 4rpx;
		margin-top: 4rpx;
	}

	.view-title {
		font-size: 40rpx;
		font-weight: 700;
		color: #2E4A7A;
	}

	.views {
		flex: 1;
		overflow: hidden;
		position: relative;
	}

	/* 快捷弹层 */
	.quick-panel {
		background-color: #F5F3EE;
		border-radius: 24rpx 24rpx 0 0;
		padding: 20rpx 32rpx calc(40rpx + env(safe-area-inset-bottom));
	}

	.quick-handle {
		width: 64rpx;
		height: 8rpx;
		border-radius: 4rpx;
		background-color: #CFC9BB;
		margin: 0 auto 24rpx;
	}

	.quick-title {
		display: block;
		font-size: 36rpx;
		font-weight: 700;
		color: #1B2740;
		margin-bottom: 28rpx;
	}

	.quick-actions {
		display: flex;
		gap: 24rpx;
	}

	.quick-btn {
		flex: 1;
		background-color: #FFFFFF;
		border-radius: 12rpx;
		padding: 28rpx 24rpx;
		display: flex;
		flex-direction: column;
	}

	.quick-icon {
		width: 72rpx;
		height: 72rpx;
		border-radius: 50%;
		display: flex;
		align-items: center;
		justify-content: center;
		margin-bottom: 16rpx;
	}

	.quick-name {
		font-size: 30rpx;
		font-weight: 600;
		color: #1B2740;
	}

	.quick-desc {
		font-size: 22rpx;
		color: #9A9484;
		margin-top: 6rpx;
	}
</style>
