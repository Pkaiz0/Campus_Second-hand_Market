import api from './index'

/** 商品列表（分页 + 筛选） */
export function getProducts(params: {
  page?: number
  page_size?: number
  keyword?: string
  category?: string
  condition?: string
  min_price?: number
  max_price?: number
  seller_id?: number
  status?: string
  include_delisted?: boolean
}) {
  return api.get('/products', { params })
}

/** 商品详情 */
export function getProductDetail(productId: number) {
  return api.get(`/products/${productId}`)
}

/** 发布商品 */
export function createProduct(data: {
  title: string
  description: string
  price: number
  category: string
  condition: string
}) {
  return api.post('/products', data)
}

/** 编辑商品 */
export function updateProduct(
  productId: number,
  data: {
    title?: string
    description?: string
    price?: number
    category?: string
    condition?: string
  }
) {
  return api.put(`/products/${productId}`, data)
}

/** 删除商品 */
export function deleteProduct(productId: number) {
  return api.delete(`/products/${productId}`)
}

/** 上传商品图片 */
export function uploadProductImage(productId: number, file: File) {
  const formData = new FormData()
  formData.append('file', file)
  return api.post(`/products/${productId}/images`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  })
}

/** 变更商品状态 */
export function updateProductStatus(productId: number, status: string) {
  return api.patch(`/products/${productId}/status`, { status })
}

/** 获取我的商品（当前登录用户，包含下架商品） */
export function getMyProducts(params?: {
  page?: number
  page_size?: number
  status?: string
}) {
  return api.get('/products/me', { params })
}
