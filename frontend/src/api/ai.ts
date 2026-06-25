import api from './index'

/** AI 智能建议：根据图片生成标题、描述、分类、成色 */
export function suggestProduct(imageData: string, hint?: string) {
  return api.post('/ai/suggest', { image_data: imageData, hint: hint || '' }, { timeout: 60000 })
}

/** 寻物小助手：自然语言搜索商品 */
export function searchProducts(message: string, history?: { role: string; content: string }[]) {
  return api.post('/ai/search', { message, history: history || [] }, { timeout: 60000 })
}
