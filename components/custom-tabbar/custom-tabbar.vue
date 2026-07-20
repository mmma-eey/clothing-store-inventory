<template>
	<view class="tabbar">
		<!-- 悬浮快捷入口 -->
		<view class="fab press" @click="openQuick">
			<uni-icons type="plus" size="26" color="#F5F3EE"></uni-icons>
		</view>
		<view class="tabbar-inner card">
			<view
				v-for="tab in tabs"
				:key="tab.key"
				class="tab-item press"
				:class="{ active: current === tab.key }"
				@click="switchTab(tab.key)"
			>
				<uni-icons :type="tab.icon" size="22" :color="current === tab.key ? '#2E4A7A' : '#9A9484'"></uni-icons>
				<text class="tab-label">{{ tab.label }}</text>
			</view>
		</view>
	</view>
</template>

<script>
	export default {
		name: 'custom-tabbar',
		props: {
			current: {
				type: String,
				default: 'inventory'
			}
		},
		data() {
			return {
				tabs: [
					{ key: 'inventory', label: '库存', icon: 'shop' },
					{ key: 'ledger', label: '记账', icon: 'calendar' },
					{ key: 'stats', label: '概览', icon: 'bars' }
				]
			}
		},
		methods: {
			switchTab(key) {
				if (key === this.current) return
				this.$emit('change', key)
			},
			openQuick() {
				this.$emit('quick')
			}
		}
	}
</script>

<style lang="scss" scoped>
	.tabbar {
		position: fixed;
		left: 0;
		right: 0;
		bottom: 0;
		padding: 0 24rpx calc(24rpx + env(safe-area-inset-bottom));
		z-index: 90;
	}

	.tabbar-inner {
		display: flex;
		align-items: center;
		justify-content: space-around;
		height: 112rpx;
		padding: 0 8rpx;
		box-shadow: 0 -4rpx 24rpx rgba(27, 39, 64, 0.08);
	}

	.tab-item {
		position: relative;
		display: flex;
		flex-direction: column;
		align-items: center;
		justify-content: center;
		width: 160rpx;
		height: 100%;
	}

	.tab-label {
		font-size: 20rpx;
		margin-top: 4rpx;
		color: #9A9484;
		letter-spacing: 2rpx;
	}

	.tab-item.active .tab-label {
		color: #2E4A7A;
		font-weight: 600;
	}

	/* 当前位置：缝线短横 */
	.tab-item.active::after {
		content: '';
		position: absolute;
		bottom: 12rpx;
		width: 32rpx;
		height: 0;
		border-bottom: 2rpx dashed #2E4A7A;
	}

	.fab {
		position: absolute;
		right: 48rpx;
		top: -44rpx;
		width: 96rpx;
		height: 96rpx;
		border-radius: 50%;
		background-color: #2E4A7A;
		display: flex;
		align-items: center;
		justify-content: center;
		box-shadow: 0 8rpx 20rpx rgba(46, 74, 122, 0.35);
		border: 6rpx solid #F5F3EE;
		z-index: 91;
	}
</style>
