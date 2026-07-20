<template>
	<view class="page">
		<scroll-view scroll-y class="form-scroll" :show-scrollbar="false" enhanced>
			<view class="form card">
				<!-- 1. 商品名称 -->
				<view class="field">
					<text class="label">商品名称 <text class="required">*</text></text>
					<input
						class="input"
						v-model="form.name"
						placeholder="如：廓形白衬衫"
						placeholder-class="ph"
						maxlength="30"
					/>
				</view>
				<view class="stitch-line"></view>

				<!-- 2. 商品图片 -->
				<view class="field">
					<text class="label">商品图片</text>
					<view class="image-field">
						<view v-if="form.image_url" class="image-preview-box press" @click="previewImage">
							<image :src="form.image_url" mode="aspectFill" class="preview-img" @error="onImageError" />
							<view class="img-remove" @click.stop="removeImage">
								<text class="remove-x">×</text>
							</view>
						</view>
						<view v-else class="upload-zone press" @click="chooseImage">
							<text class="upload-plus">+</text>
							<text class="upload-tip">上传图片</text>
							<text v-if="uploading" class="uploading-text">上传中…</text>
						</view>
						<view class="img-hint">
							<text class="img-hint-text">支持拍照或从相册选择，自动上传至云存储</text>
						</view>
					</view>
				</view>
				<view class="stitch-line"></view>

				<!-- 3. 单号 -->
				<view class="field">
					<text class="label">单号 <text class="required">*</text></text>
					<input
						class="input order-input"
						v-model="form.order_number"
						placeholder="IV-2026-XXX"
						placeholder-class="ph"
						maxlength="20"
					/>
				</view>
				<view class="stitch-line"></view>

				<!-- 4. 商品分类 -->
				<view class="field">
					<text class="label">商品分类 <text class="required">*</text></text>
					<view class="chips">
						<view
							v-for="cat in CATEGORIES"
							:key="cat"
							class="chip press"
							:class="{ 'chip-active': form.category === cat }"
							@click="form.category = cat"
						>
							<text class="chip-text">{{ cat }}</text>
						</view>
					</view>
				</view>
				<view class="stitch-line"></view>

				<!-- 5. 子分类 -->
				<view class="field">
					<text class="label">子分类</text>
					<input
						class="input"
						v-model="form.sub_category"
						placeholder="如：衬衫、牛仔裤"
						placeholder-class="ph"
						maxlength="20"
					/>
				</view>
				<view class="stitch-line"></view>

				<!-- 6. 商家来源 -->
				<view class="field">
					<text class="label">商家来源 <text class="required">*</text></text>
					<input
						class="input"
						v-model="form.supplier"
						placeholder="如：杭州织造厂"
						placeholder-class="ph"
						maxlength="30"
					/>
				</view>
				<view class="stitch-line"></view>

				<!-- 7. 进价(元) -->
				<view class="field">
					<text class="label">进价(元) <text class="required">*</text></text>
					<view class="price-wrap">
						<text class="price-symbol">¥</text>
						<input
							class="input price-input"
							v-model="form.purchase_price"
							type="digit"
							placeholder="0.00"
							placeholder-class="ph"
						/>
					</view>
				</view>
				<view class="stitch-line"></view>

				<!-- 8. 尺码与库存 -->
				<view class="field">
					<text class="label">尺码与库存 <text class="required">*</text></text>
					<view class="size-rows">
						<view
							v-for="(row, idx) in form.sizeRows"
							:key="idx"
							class="size-row"
						>
							<view class="size-chips">
								<view
									v-for="s in SIZES"
									:key="s"
									class="chip chip-sm press"
									:class="{ 'chip-active': row.size === s }"
									@click="row.size = row.size === s ? '' : s"
								>
									<text class="chip-text">{{ s }}</text>
								</view>
							</view>
							<view class="qty-wrap">
								<input
									class="qty-input"
									v-model.number="row.qty"
									type="number"
									placeholder="数量"
									placeholder-class="ph"
								/>
								<view
									v-if="form.sizeRows.length > 1"
									class="remove-btn press"
									@click="removeSizeRow(idx)"
								>
									<text class="remove-icon">✕</text>
								</view>
							</view>
						</view>
						<view class="add-size-row press" @click="addSizeRow">
							<text class="add-icon">+</text>
							<text class="add-text">添加尺码</text>
						</view>
					</view>
				</view>
			</view>

			<!-- 批量导入 -->
			<view class="batch-link press" @click="openBatch">
				<text class="batch-link-icon">📋</text>
				<text class="batch-link-text">批量导入多款商品</text>
				<text class="batch-link-arrow">›</text>
			</view>
		</scroll-view>

		<!-- 保存 -->
		<view class="footer">
			<view class="save-btn press" @click="save">
				<text class="save-text">{{ isEdit ? '保存修改' : '确认入库' }}</text>
			</view>
		</view>

		<!-- 批量导入弹层 -->
		<uni-popup ref="batchPopup" type="bottom" :safe-area="true">
			<view class="batch-panel">
				<view class="batch-handle"></view>
				<text class="batch-title">批量导入</text>
				<text class="batch-desc">每行一款，格式：名称,分类,尺码(逗号分隔),数量(逗号分隔对应),进价,商家,单号</text>
				<textarea
					class="batch-input"
					v-model="batchText"
					placeholder="针织开衫,上衣,S M L,10 15 8,139,杭州织造厂,IV-2026-099&#10;帆布托特包,包,均码,20,79,广州皮具厂,IV-2026-100"
					maxlength="2000"
				></textarea>
				<view class="batch-actions">
					<view class="batch-cancel press" @click="closeBatch">
						<text class="batch-cancel-text">取消</text>
					</view>
					<view class="batch-confirm press" @click="doBatchImport">
						<text class="batch-confirm-text">导入</text>
					</view>
				</view>
			</view>
		</uni-popup>
	</view>
</template>

<script>
import {
	CATEGORIES,
	SIZES,
	addProduct,
	updateProduct,
	getProduct,
	loadStore
} from '@/common/store.js'
import { inventoryApi, uploadApi } from '@/common/api.js'

const CATEGORIES_NEW = ['裙子', '裤子', '上衣', '外套', '内衣', '帽子', '饰品', '鞋', '包', '套装', '其他']
const SIZES_NEW = ['均码', 'XXS', 'XS', 'S', 'M', 'L', 'XL', 'XXL', '3XL']

function generateOrderNumber() {
	const now = new Date()
	const y = now.getFullYear()
	const m = String(now.getMonth() + 1).padStart(2, '0')
	const d = String(now.getDate()).padStart(2, '0')
	const rand = String(Math.floor(Math.random() * 900) + 100)
	return `IV-${y}${m}${d}-${rand}`
}

export default {
	data() {
		return {
			isEdit: false,
			editId: '',
			CATEGORIES: CATEGORIES_NEW,
			SIZES: SIZES_NEW,
			form: {
				name: '',
				image_url: '',
				order_number: '',
				category: CATEGORIES_NEW[0],
				sub_category: '',
				supplier: '',
				purchase_price: '',
				sizeRows: [{ size: 'M', qty: 0 }]
			},
			batchText: '',
			uploading: false
		}
	},
	onLoad(options) {
		loadStore()
		if (options && options.id) {
			this.isEdit = true
			this.editId = options.id
			this.fetchProduct(options.id)
		} else {
			this.form.order_number = generateOrderNumber()
		}
	},
	methods: {
		async fetchProduct(id) {
			try {
				const res = await inventoryApi.get(id)
				const p = (res && res.data) ? res.data : res
				if (p) {
					this.form.name = p.name || ''
					this.form.image_url = p.image_url || ''
					this.form.order_number = p.order_number || ''
					this.form.category = p.category || CATEGORIES_NEW[0]
					this.form.sub_category = p.sub_category || ''
					this.form.supplier = p.supplier || ''
					this.form.purchase_price = p.purchase_price != null ? String(p.purchase_price) : ''

					if (p.size_quantity && typeof p.size_quantity === 'object') {
						const rows = []
						Object.keys(p.size_quantity).forEach(sz => {
							rows.push({ size: sz, qty: Number(p.size_quantity[sz]) || 0 })
						})
						this.form.sizeRows = rows.length ? rows : [{ size: 'M', qty: 0 }]
					} else if (p.size) {
						const sizes = p.size.split(',').map(s => s.trim()).filter(s => s)
						this.form.sizeRows = sizes.map(sz => ({ size: sz, qty: 0 }))
					}
				}
				uni.setNavigationBarTitle({ title: '编辑商品' })
			} catch (e) {
				const p = getProduct(id)
				if (p) {
					this.form.name = p.name || ''
					this.form.image_url = p.image_url || ''
					this.form.order_number = p.order_number || ''
					this.form.category = p.category || CATEGORIES_NEW[0]
					this.form.sub_category = p.sub_category || ''
					this.form.supplier = p.supplier || ''
					this.form.purchase_price = p.purchase_price != null ? String(p.purchase_price) : ''
					if (p.sizeRows && p.sizeRows.length) {
						this.form.sizeRows = p.sizeRows
					}
				}
				uni.setNavigationBarTitle({ title: '编辑商品' })
			}
		},
		addSizeRow() {
			this.form.sizeRows.push({ size: '', qty: 0 })
		},
		removeSizeRow(idx) {
			if (this.form.sizeRows.length <= 1) return
			this.form.sizeRows.splice(idx, 1)
		},
		onImageError() {
			uni.showToast({ title: '图片加载失败', icon: 'none' })
		},
		chooseImage() {
			uni.chooseImage({
				count: 1,
				sizeType: ['compressed'],
				sourceType: ['album', 'camera'],
				success: (res) => {
					const filePath = res.tempFilePaths && res.tempFilePaths[0]
					if (!filePath) return
					this.doUploadImage(filePath)
				}
			})
		},
		async doUploadImage(filePath) {
			this.uploading = true
			uni.showLoading({ title: '上传中…', mask: true })
			try {
				// 检测平台：微信小程序用 wx.cloud 直传 COS，其他平台走后端中转
				const platform = uni.getSystemInfoSync().platform
				let url = ''
				if (platform === 'mp-weixin' && typeof wx !== 'undefined' && wx.cloud) {
					url = await this.uploadViaWxCloud(filePath)
				} else {
					url = await this.uploadViaBackend(filePath)
				}

				if (url) {
					this.form.image_url = url
					uni.showToast({ title: '上传成功', icon: 'success' })
				} else {
					uni.showToast({ title: '上传失败，请重试', icon: 'none' })
				}
			} catch (e) {
				console.error('图片上传失败:', e)
				uni.showToast({ title: e.message || '上传失败', icon: 'none' })
			} finally {
				this.uploading = false
				uni.hideLoading()
			}
		},
		async uploadViaWxCloud(filePath) {
			try {
				const envId = 'prod-d2gyac5uf38502707'
				// 步骤1: 直传到微信云托管对象存储
				const uploadRes = await new Promise((resolve, reject) => {
					wx.cloud.uploadFile({
						cloudPath: 'inventory/' + Date.now() + '_' + Math.random().toString(36).slice(2, 8) + '.jpg',
						filePath: filePath,
						config: { env: envId },
						success: resolve,
						fail: reject
					})
				})
				const fileID = uploadRes.fileID
				console.log('wx.cloud 上传成功, cloudID:', fileID)

				// 步骤2: 转成临时 HTTPS URL
				const tempRes = await new Promise((resolve, reject) => {
					wx.cloud.getTempFileURL({
						fileList: [fileID],
						success: resolve,
						fail: reject
					})
				})
				const tempUrl = tempRes.fileList[0].tempFileURL

				// 步骤3: 剥离签名参数，得到永久 COS 公网 URL
				const permanentUrl = tempUrl.split('?')[0]
				return permanentUrl
			} catch (e) {
				console.warn('wx.cloud 上传失败，回退到后端上传:', e)
				return await this.uploadViaBackend(filePath)
			}
		},
		async uploadViaBackend(filePath) {
			const result = await uploadApi.uploadImage(filePath)
			return result ? result.url : ''
		},
		removeImage() {
			uni.showModal({
				title: '提示',
				content: '确定移除这张图片吗？',
				success: (res) => {
					if (res.confirm) {
						this.form.image_url = ''
					}
				}
			})
		},
		previewImage() {
			if (!this.form.image_url) return
			uni.previewImage({
				urls: [this.form.image_url],
				current: this.form.image_url
			})
		},
		validate() {
			if (!this.form.name.trim()) {
				uni.showToast({ title: '请填写商品名称', icon: 'none' })
				return false
			}
			if (!this.form.order_number.trim()) {
				uni.showToast({ title: '请填写单号', icon: 'none' })
				return false
			}
			if (!this.form.category) {
				uni.showToast({ title: '请选择商品分类', icon: 'none' })
				return false
			}
			if (!this.form.supplier.trim()) {
				uni.showToast({ title: '请填写商家来源', icon: 'none' })
				return false
			}
			const price = Number(this.form.purchase_price)
			if (!this.form.purchase_price || isNaN(price) || price <= 0) {
				uni.showToast({ title: '请填写正确的进价', icon: 'none' })
				return false
			}
			const validRows = this.form.sizeRows.filter(r => r.size && r.qty > 0)
			if (!validRows.length) {
				uni.showToast({ title: '请至少设置一个尺码与库存数量', icon: 'none' })
				return false
			}
			return true
		},
		buildData() {
			const validRows = this.form.sizeRows.filter(r => r.size)
			const sizeList = validRows.map(r => r.size)
			const sizeQty = {}
			validRows.forEach(r => {
				sizeQty[r.size] = Number(r.qty) || 0
			})
			return {
				name: this.form.name.trim(),
				image_url: this.form.image_url.trim(),
				order_number: this.form.order_number.trim(),
				category: this.form.category,
				sub_category: this.form.sub_category.trim(),
				purchase_price: Number(this.form.purchase_price),
				supplier: this.form.supplier.trim(),
				size: sizeList.join(','),
				size_quantity: sizeQty
			}
		},
		save() {
			if (!this.validate()) return
			const data = this.buildData()
			if (this.isEdit) {
				updateProduct(this.editId, data)
				uni.showToast({ title: '已保存修改', icon: 'success' })
			} else {
				addProduct(data)
				uni.showToast({ title: '入库成功', icon: 'success' })
			}
			setTimeout(() => uni.navigateBack(), 600)
		},
		openBatch() {
			this.$refs.batchPopup.open()
		},
		closeBatch() {
			this.$refs.batchPopup.close()
		},
		doBatchImport() {
			const lines = this.batchText.split('\n').map(l => l.trim()).filter(l => l)
			if (!lines.length) {
				uni.showToast({ title: '请先粘贴商品数据', icon: 'none' })
				return
			}
			let ok = 0
			let fail = 0
			lines.forEach(line => {
				const parts = line.split(/[,，]/).map(s => s.trim())
				if (parts.length < 7) { fail++; return }
				const [name, category, sizeStr, qtyStr, price, supplier, orderNumber] = parts
				const sizeNames = sizeStr.split(/\s+/).filter(s => s)
				const qtys = qtyStr.split(/\s+/).map(Number)
				if (!name || !sizeNames.length || isNaN(Number(price)) || !supplier) { fail++; return }
				const sizeQty = {}
				sizeNames.forEach((s, i) => {
					sizeQty[s] = qtys[i] && !isNaN(qtys[i]) ? qtys[i] : 0
				})
				addProduct({
					name,
					image_url: '',
					order_number: orderNumber || generateOrderNumber(),
					category: CATEGORIES_NEW.includes(category) ? category : CATEGORIES_NEW[0],
					sub_category: '',
					purchase_price: Number(price),
					supplier,
					size: sizeNames.join(','),
					size_quantity: sizeQty
				})
				ok++
			})
			this.closeBatch()
			uni.showToast({
				title: fail ? `导入 ${ok} 款，${fail} 行格式有误` : `成功导入 ${ok} 款商品`,
				icon: 'none',
				duration: 2000
			})
			if (ok) setTimeout(() => uni.navigateBack(), 1500)
		}
	}
}
</script>

<style lang="scss" scoped>
.page {
	display: flex;
	flex-direction: column;
	height: 100vh;
	background-color: #F7F4EF;
}

.form-scroll {
	flex: 1;
	padding: 24rpx;
	box-sizing: border-box;
}

.card {
	background-color: #FFFFFF;
	border-radius: 12rpx;
	box-shadow: 0 2rpx 16rpx rgba(26, 39, 68, 0.06);
}

.form {
	padding: 8rpx 28rpx;
}

.field {
	padding: 28rpx 0;
}

.label {
	display: block;
	font-size: 24rpx;
	color: #9A9484;
	letter-spacing: 2rpx;
	margin-bottom: 20rpx;
}

.required {
	color: #C2452D;
}

.input {
	font-size: 32rpx;
	color: #1A2744;
	height: 64rpx;
}

.ph {
	color: #CFC9BB;
	font-size: 30rpx;
}

.order-input {
	font-family: 'Courier New', Courier, monospace;
	letter-spacing: 2rpx;
}

/* 图片上传区 */
.image-field {
	display: flex;
	flex-direction: column;
	gap: 12rpx;
}

.upload-zone {
	width: 220rpx;
	height: 220rpx;
	background: #FAF7F0;
	border: 2rpx dashed #CCC3AD;
	border-radius: 12rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	gap: 8rpx;
	transition: all 0.2s ease;
}

.upload-zone:active {
	background: #F2EDE0;
	border-color: #2E4A7A;
}

.upload-plus {
	font-size: 56rpx;
	color: #C4BBA4;
	font-weight: 300;
	line-height: 1;
}

.upload-tip {
	font-size: 22rpx;
	color: #9A9484;
}

.uploading-text {
	font-size: 20rpx;
	color: #2E4A7A;
}

.image-preview-box {
	position: relative;
	width: 220rpx;
	height: 220rpx;
	border-radius: 12rpx;
	overflow: hidden;
	border: 2rpx solid #E3DED2;
}

.preview-img {
	width: 100%;
	height: 100%;
	display: block;
}

.img-remove {
	position: absolute;
	top: 8rpx;
	right: 8rpx;
	width: 40rpx;
	height: 40rpx;
	border-radius: 50%;
	background: rgba(194, 69, 45, 0.9);
	display: flex;
	align-items: center;
	justify-content: center;
}

.remove-x {
	color: #fff;
	font-size: 28rpx;
	line-height: 1;
	margin-top: -2rpx;
}

.img-hint {
	display: flex;
	align-items: center;
	gap: 6rpx;
}

.img-hint-text {
	font-size: 20rpx;
	color: #B0A894;
}

/* 虚线分隔 */
.stitch-line {
	height: 1rpx;
	background-image: repeating-linear-gradient(
		90deg,
		#DDD8CB 0,
		#DDD8CB 8rpx,
		transparent 8rpx,
		transparent 16rpx
	);
}

/* 分类 chips */
.chips {
	display: flex;
	flex-wrap: wrap;
	gap: 16rpx;
}

.chip {
	padding: 12rpx 32rpx;
	border-radius: 32rpx;
	background-color: #F0EDE5;
	transition: all 0.15s ease;
}

.chip-sm {
	padding: 10rpx 24rpx;
}

.chip-text {
	font-size: 26rpx;
	color: #6B6558;
}

.chip-active {
	background-color: #2E4A7A;
}

.chip-active .chip-text {
	color: #F5F3EE;
	font-weight: 600;
}

/* 按压缩放反馈 */
.press:active {
	transform: scale(0.96);
	transition: transform 0.1s ease;
}

/* 进价 */
.price-wrap {
	display: flex;
	align-items: baseline;
}

.price-symbol {
	font-size: 32rpx;
	color: #1A2744;
	margin-right: 8rpx;
	font-weight: 600;
}

.price-input {
	flex: 1;
	font-size: 36rpx;
	font-weight: 600;
}

/* 尺码与库存 */
.size-rows {
	display: flex;
	flex-direction: column;
	gap: 24rpx;
}

.size-row {
	display: flex;
	flex-direction: column;
	gap: 16rpx;
	padding: 20rpx;
	background-color: #FAF9F6;
	border-radius: 8rpx;
}

.size-chips {
	display: flex;
	flex-wrap: wrap;
	gap: 12rpx;
}

.qty-wrap {
	display: flex;
	align-items: center;
	gap: 16rpx;
}

.qty-input {
	flex: 1;
	height: 64rpx;
	font-size: 30rpx;
	color: #1A2744;
	background-color: #FFFFFF;
	border-radius: 8rpx;
	padding: 0 20rpx;
	border: 1rpx solid #E3DED2;
}

.remove-btn {
	width: 56rpx;
	height: 56rpx;
	border-radius: 50%;
	background-color: #F0EDE5;
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
}

.remove-icon {
	font-size: 28rpx;
	color: #C2452D;
	font-weight: 700;
}

.add-size-row {
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 8rpx;
	padding: 20rpx;
	border: 2rpx dashed #DDD8CB;
	border-radius: 8rpx;
}

.add-icon {
	font-size: 32rpx;
	color: #2E4A7A;
	font-weight: 600;
}

.add-text {
	font-size: 26rpx;
	color: #2E4A7A;
	font-weight: 600;
}

/* 批量导入入口 */
.batch-link {
	display: flex;
	align-items: center;
	gap: 12rpx;
	margin: 24rpx 8rpx;
	padding: 24rpx;
	background-color: #FFFFFF;
	border-radius: 12rpx;
	box-shadow: 0 2rpx 16rpx rgba(26, 39, 68, 0.06);
}

.batch-link-icon {
	font-size: 32rpx;
}

.batch-link-text {
	flex: 1;
	font-size: 26rpx;
	color: #2E4A7A;
	font-weight: 600;
}

.batch-link-arrow {
	font-size: 32rpx;
	color: #9A9484;
}

/* 底部保存 */
.footer {
	padding: 20rpx 24rpx calc(32rpx + env(safe-area-inset-bottom));
	background-color: #F7F4EF;
}

.save-btn {
	height: 96rpx;
	border-radius: 12rpx;
	background-color: #2E4A7A;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 8rpx 20rpx rgba(46, 74, 122, 0.3);
}

.save-text {
	font-size: 32rpx;
	font-weight: 600;
	color: #F5F3EE;
	letter-spacing: 4rpx;
}

/* 批量导入弹层 */
.batch-panel {
	background-color: #F7F4EF;
	border-radius: 24rpx 24rpx 0 0;
	padding: 20rpx 32rpx calc(40rpx + env(safe-area-inset-bottom));
}

.batch-handle {
	width: 64rpx;
	height: 8rpx;
	border-radius: 4rpx;
	background-color: #CFC9BB;
	margin: 0 auto 24rpx;
}

.batch-title {
	display: block;
	font-size: 36rpx;
	font-weight: 700;
	color: #1A2744;
}

.batch-desc {
	display: block;
	font-size: 22rpx;
	color: #9A9484;
	margin: 12rpx 0 20rpx;
	line-height: 1.6;
}

.batch-input {
	width: 100%;
	height: 280rpx;
	background-color: #FFFFFF;
	border-radius: 12rpx;
	padding: 20rpx;
	font-size: 26rpx;
	color: #1A2744;
	box-sizing: border-box;
}

.batch-actions {
	display: flex;
	gap: 24rpx;
	margin-top: 28rpx;
}

.batch-cancel {
	flex: 1;
	height: 88rpx;
	border-radius: 12rpx;
	background-color: #E3DED2;
	display: flex;
	align-items: center;
	justify-content: center;
}

.batch-cancel-text {
	font-size: 30rpx;
	color: #6B6558;
}

.batch-confirm {
	flex: 2;
	height: 88rpx;
	border-radius: 12rpx;
	background-color: #2E4A7A;
	display: flex;
	align-items: center;
	justify-content: center;
}

.batch-confirm-text {
	font-size: 30rpx;
	font-weight: 600;
	color: #F5F3EE;
}
</style>
