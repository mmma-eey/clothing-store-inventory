<template>
	<scroll-view scroll-y class="view" :show-scrollbar="false" enhanced>
		<!-- 今日速览 -->
		<view class="hero card">
			<view v-if="syncing" class="sync-dot"></view>
			<text class="hero-label">今日收入</text>
			<text class="hero-num font-display font-num">¥{{ todayIncome }}</text>
			<view class="hero-sub">
				<text class="hero-sub-text">本月结余 ¥{{ monthBalance }}</text>
				<text class="hero-sub-divider">·</text>
				<text class="hero-sub-text">库存 {{ stock.kinds }} 款 / {{ stock.totalQty }} 件</text>
			</view>
		</view>

		<!-- 近 7 日趋势 -->
		<view class="card panel rise-in">
			<view class="panel-head">
				<text class="panel-title font-display">近 7 日营收</text>
				<view class="panel-legend">
					<view class="legend-item">
						<view class="legend-dot" style="background-color: #3E7C59;"></view>
						<text class="legend-text">收入</text>
					</view>
					<view class="legend-item">
						<view class="legend-dot" style="background-color: rgba(194, 69, 45, 0.55);"></view>
						<text class="legend-text">支出</text>
					</view>
				</view>
			</view>
			<view class="chart">
				<view v-for="(day, index) in trend" :key="day.date" class="chart-col">
					<view class="chart-bars">
						<view
							class="bar bar-in"
							:style="{ height: chartReady ? barHeight(day.income) : '0rpx', transitionDelay: index * 60 + 'ms' }"
						></view>
						<view
							class="bar bar-out"
							:style="{ height: chartReady ? barHeight(day.expense) : '0rpx', transitionDelay: index * 60 + 'ms' }"
						></view>
					</view>
					<text class="chart-label">{{ day.label }}</text>
				</view>
			</view>
		</view>

		<!-- 支付方式占比 -->
		<view class="card panel rise-in" style="animation-delay: 80ms;">
			<view class="panel-head">
				<text class="panel-title font-display">支付方式构成</text>
			</view>
			<view v-if="!payBreakdown.length" class="panel-empty">
				<text class="panel-empty-text">暂无交易数据</text>
			</view>
			<view v-for="item in payBreakdown" :key="item.name" class="pay-row">
				<view class="pay-chip" :style="{ backgroundColor: item.color }">
					<text class="pay-chip-text">{{ item.name.charAt(0) }}</text>
				</view>
				<view class="pay-info">
					<view class="pay-line">
						<text class="pay-name">{{ item.name }}</text>
						<text class="pay-amount font-num">¥{{ item.amount }} · {{ Math.round(item.ratio * 100) }}%</text>
					</view>
					<view class="pay-track">
						<view
							class="pay-fill"
							:class="{ 'bar-on': chartReady }"
							:style="{ backgroundColor: item.color, width: chartReady ? Math.max(item.ratio * 100, 2) + '%' : '0%' }"
						></view>
					</view>
				</view>
			</view>
		</view>

		<!-- 库存预警 -->
		<view v-if="lowStock.length" class="card panel rise-in" style="animation-delay: 160ms;">
			<view class="panel-head">
				<text class="panel-title font-display">补货提醒</text>
				<text class="panel-badge">{{ lowStock.length }} 款</text>
			</view>
			<view v-for="p in lowStock.slice(0, 5)" :key="p.id" class="low-row">
				<view class="low-swatch" :style="{ backgroundColor: p.colorHex }"></view>
				<text class="low-name">{{ p.name }}</text>
				<text class="low-qty font-num">仅剩 {{ p.total_quantity || p.qty }} 件</text>
			</view>
		</view>

		<view class="list-tail"></view>
	</scroll-view>
</template>

<script>
	import {
		getState,
		loadStore,
		recordsOfDate,
		monthSummary,
		dailyTrend,
		payMethodBreakdown,
		lowStockProducts,
		stockSummary,
		formatDate
	} from '@/common/store.js'

	export default {
		name: 'stats-view',
		data() {
			return {
				todayIncome: 0,
				monthBalance: 0,
				stock: { kinds: 0, totalQty: 0 },
				trend: [],
				payBreakdown: [],
				lowStock: [],
				chartReady: false,
				syncing: false
			}
		},
		created() {
			this.reload()
		},
		methods: {
			reload() {
				const today = formatDate(new Date())
				this.todayIncome = recordsOfDate(today)
					.filter(r => r.type === 'income')
					.reduce((s, r) => s + r.amount, 0)
				const now = new Date()
				this.monthBalance = monthSummary(now.getFullYear(), now.getMonth() + 1).balance
				this.stock = stockSummary()
				this.trend = dailyTrend(7)
				this.payBreakdown = payMethodBreakdown()
				this.lowStock = lowStockProducts().sort((a, b) => (a.total_quantity || a.qty) - (b.total_quantity || b.qty))
				this.chartReady = false
				setTimeout(() => {
					this.chartReady = true
				}, 60)
				// Async refresh from API
				this.syncing = true
				loadStore()
				setTimeout(() => {
					this.syncing = false
				}, 5000)
			},
			barHeight(value) {
				const max = Math.max.apply(null, this.trend.map(d => Math.max(d.income, d.expense)).concat([1]))
				const h = Math.round(value / max * 200)
				return Math.max(h, value > 0 ? 8 : 0) + 'rpx'
			}
		}
	}
</script>

<style lang="scss" scoped>
	.view {
		height: 100%;
		padding: 0 24rpx;
		box-sizing: border-box;
	}

	/* 今日速览 */
	.hero {
		padding: 36rpx 32rpx;
		margin-bottom: 20rpx;
		background: linear-gradient(135deg, #2E4A7A 0%, #1B2740 100%);
		position: relative;
	}

	.sync-dot {
		position: absolute;
		top: 20rpx;
		right: 24rpx;
		width: 14rpx;
		height: 14rpx;
		border-radius: 50%;
		background-color: #3E7C59;
		animation: sync-pulse 1.4s ease-in-out infinite;
	}

	@keyframes sync-pulse {
		0%, 100% { opacity: 0.4; transform: scale(0.8); }
		50% { opacity: 1; transform: scale(1.2); }
	}

	.hero-label {
		font-size: 22rpx;
		color: rgba(245, 243, 238, 0.65);
		letter-spacing: 4rpx;
	}

	.hero-num {
		display: block;
		font-size: 72rpx;
		font-weight: 700;
		color: #F5F3EE;
		margin: 12rpx 0 16rpx;
	}

	.hero-sub {
		display: flex;
		align-items: center;
		gap: 12rpx;
	}

	.hero-sub-text {
		font-size: 22rpx;
		color: rgba(245, 243, 238, 0.75);
	}

	.hero-sub-divider {
		color: rgba(245, 243, 238, 0.4);
	}

	/* 面板 */
	.panel {
		padding: 28rpx 24rpx;
		margin-bottom: 20rpx;
	}

	.panel-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: 24rpx;
	}

	.panel-title {
		font-size: 30rpx;
		font-weight: 700;
		color: #1B2740;
	}

	.panel-badge {
		font-size: 20rpx;
		color: #C2452D;
		background-color: rgba(194, 69, 45, 0.1);
		padding: 4rpx 16rpx;
		border-radius: 20rpx;
	}

	.panel-legend {
		display: flex;
		gap: 20rpx;
	}

	.legend-item {
		display: flex;
		align-items: center;
		gap: 8rpx;
	}

	.legend-dot {
		width: 16rpx;
		height: 16rpx;
		border-radius: 4rpx;
	}

	.legend-text {
		font-size: 20rpx;
		color: #9A9484;
	}

	.panel-empty-text {
		font-size: 24rpx;
		color: #9A9484;
	}

	/* 趋势图 */
	.chart {
		display: flex;
		align-items: flex-end;
		height: 240rpx;
	}

	.chart-col {
		flex: 1;
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.chart-bars {
		display: flex;
		align-items: flex-end;
		gap: 6rpx;
		height: 200rpx;
	}

	.bar {
		width: 16rpx;
		border-radius: 4rpx 4rpx 0 0;
		height: 0;
		transition: height 0.6s cubic-bezier(0.22, 0.9, 0.3, 1);
	}

	.bar-in { background-color: #3E7C59; }
	.bar-out { background-color: rgba(194, 69, 45, 0.55); }

	.chart-label {
		font-size: 18rpx;
		color: #9A9484;
		margin-top: 10rpx;
	}

	/* 支付方式 */
	.pay-row {
		display: flex;
		align-items: center;
		margin-bottom: 24rpx;
	}

	.pay-row:last-child {
		margin-bottom: 0;
	}

	.pay-chip {
		width: 56rpx;
		height: 56rpx;
		border-radius: 8rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		margin-right: 20rpx;
	}

	.pay-chip-text {
		font-size: 26rpx;
		font-weight: 700;
		color: #FFFFFF;
	}

	.pay-info {
		flex: 1;
	}

	.pay-line {
		display: flex;
		justify-content: space-between;
		margin-bottom: 10rpx;
	}

	.pay-name {
		font-size: 26rpx;
		font-weight: 600;
		color: #1B2740;
	}

	.pay-amount {
		font-size: 24rpx;
		color: #6B6558;
	}

	.pay-track {
		height: 12rpx;
		border-radius: 6rpx;
		background-color: #F0EDE5;
		overflow: hidden;
	}

	.pay-fill {
		height: 100%;
		border-radius: 6rpx;
		width: 0;
		transition: width 0.6s cubic-bezier(0.22, 0.9, 0.3, 1);
	}

	/* 补货提醒 */
	.low-row {
		display: flex;
		align-items: center;
		padding: 16rpx 0;
		border-bottom: 1rpx dashed #E3DED2;
	}

	.low-row:last-child {
		border-bottom: none;
	}

	.low-swatch {
		width: 40rpx;
		height: 40rpx;
		border-radius: 6rpx;
		border: 1rpx solid rgba(27, 39, 64, 0.08);
		margin-right: 16rpx;
	}

	.low-name {
		flex: 1;
		font-size: 26rpx;
		color: #1B2740;
	}

	.low-qty {
		font-size: 24rpx;
		color: #C2452D;
		font-weight: 600;
	}

	.list-tail {
		height: 180rpx;
	}
</style>
